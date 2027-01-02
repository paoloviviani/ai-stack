#!/usr/bin/env bash
# Elephant-1 in plain vLLM 0.35.0 beside a running speech server, in the GPU share of another judge model.
#   GRANITE=<container> VOXTRAL=<container> MODEL=<folder with baselabs/elephant-1> OUT=<new folder> ./elephant-vllm.sh
# Stops GRANITE, tries Elephant-1 in steps until one fits, runs compare.mjs on it one request at a time, then always starts
# GRANITE again. VOXTRAL is only read: if it stops answering twice in a row, Elephant-1 is removed at once.
# vLLM makes the smaller weights itself while it loads the original ones; nothing is downloaded or installed.
set -uo pipefail
: "${GRANITE:?}" "${VOXTRAL:?}" "${MODEL:?}" "${OUT:?}"
IMAGE=${IMAGE:-vllm/vllm-openai:v0.35.0}; PORT=${PORT:-18077}; NAME=elephant-test
HERE=$(cd "$(dirname "$0")" && pwd); mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd); MODEL=$(cd "$MODEL" && pwd) || exit 1
say() { echo "$(date -u +%H:%M:%S) $*" | tee -a "$OUT/summary.txt"; }
die() { say "STOP: $*"; exit 1; }
inspect() { docker inspect -f '{{.Id}} {{.State.StartedAt}} {{.RestartCount}}' "$1"; }
gpu() { nvidia-smi --query-gpu=memory.total,memory.used,memory.free --format=csv,noheader,nounits | head -1; }
python3 - "$OUT/tone.wav" <<'P'
import math,struct,sys,wave
w=wave.open(sys.argv[1],"wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000)
w.writeframes(b"".join(struct.pack("<h",int(6000*math.sin(i*.17))) for i in range(32000)));w.close()
P
speech() { docker exec -i "$VOXTRAL" curl -sS -o /dev/null -w '%{http_code} %{time_total}' --max-time 20 -F model=voxtral-mini-4b-realtime \
	-F 'file=@-;filename=tone.wav;type=audio/wav' http://127.0.0.1:8000/v1/audio/transcriptions < "$OUT/tone.wav" 2>/dev/null; }
bad=0
speech_ok() { local r; r=$(speech); echo "$(date -u +%H:%M:%S) $r" >> "$OUT/speech.txt"; if [[ $r == 200* ]]; then bad=0; else bad=$((bad+1)); fi; (( bad < 2 )); }

docker image inspect "$IMAGE" >/dev/null 2>&1 || die "no image $IMAGE on this machine"
[[ $(docker inspect -f '{{.State.Running}}' "$GRANITE") == true ]] || die "$GRANITE is not running"
docker inspect "$NAME" >/dev/null 2>&1 && die "a container named $NAME exists already"
python3 -c 'import json,sys; c=json.load(open(sys.argv[1])); assert c["modeling_overrides"]["readout"]=="slot_lm"; assert "quantization_config" not in c' "$MODEL/config.json" || die "MODEL must hold the original baselabs/elephant-1"
VOX=$(inspect "$VOXTRAL") || die "no container $VOXTRAL"
[[ $(speech) == 200* ]] || die "the speech server does not answer before the test, so nothing was touched"
say "before: GPU total/used/free MiB $(gpu); speech $(speech)"

# A Hugging Face cache folder holds links to ../../blobs, so the whole cache entry has to be mounted for them to work.
MOUNT=$MODEL; INSIDE=/model
if [[ -n $(find "$MODEL" -maxdepth 1 -type l | head -1) ]]; then MOUNT=$(cd "$MODEL/../.." && pwd); INSIDE=/model${MODEL#"$MOUNT"}; fi

restore() {
	trap - EXIT INT TERM
	docker rm -f "$NAME" >/dev/null 2>&1
	docker start "$GRANITE" >/dev/null || say "GRANITE DID NOT START: start it by hand"
	local h=""; for _ in $(seq 1 120); do docker exec "$GRANITE" curl -fsS http://127.0.0.1:8000/health >/dev/null 2>&1 && { h=yes; break; }; sleep 5; done
	say "after: judge back: ${h:-NO, CHECK IT}; GPU $(gpu); speech $(speech)"
	[[ $(inspect "$VOXTRAL") == "$VOX" ]] && say "speech server: same container, never restarted" || say "SPEECH SERVER CHANGED: $VOX -> $(inspect "$VOXTRAL")"
	say "speech probes: $(grep -c ' 200 ' "$OUT/speech.txt" 2>/dev/null || true) fine, $(grep -vc ' 200 ' "$OUT/speech.txt" 2>/dev/null || true) not"
}
trap restore EXIT; trap 'exit 130' INT TERM
docker stop -t 30 "$GRANITE" >/dev/null || die "could not stop $GRANITE"
sleep 8; say "judge stopped: GPU $(gpu)"

E8='{"weight":"fp8_per_channel_static","activation":null}'
ATT='re:.*layers\\.\\d+\\.(self_attn|linear_attn)\\.(?!conv1d|in_proj_(ba|b|a)$).*'; MLP='re:.*layers\\.\\d+\\.mlp\\..*'
W8="{\"targets\":{\"$ATT\":$E8,\"$MLP\":$E8,\"re:.*lm_head\$\":$E8}}"                    # all 8-bit
MIX="{\"targets\":{\"$ATT\":$E8,\"$MLP\":\"nvfp4_weight_only\"}}"                          # 4-bit MLP, 8-bit attention, 16-bit answer layer
W4="{\"targets\":{\"$ATT\":\"nvfp4_weight_only\",\"$MLP\":\"nvfp4_weight_only\"}}"         # 4-bit, 16-bit answer layer

try() { # name, share of the card, context length, quantization
	local name=$1 share=$2 len=$3 q=$4 total used free
	IFS=', ' read -r total used free <<< "$(gpu)"
	if (( free < $(python3 -c "print(int($total*$share)+300)") )); then say "$name at $share: only $free MiB free, skipped"; return 1; fi
	docker run -d --name "$NAME" --runtime nvidia -e NVIDIA_VISIBLE_DEVICES="${GPU:-all}" -e HF_HUB_OFFLINE=1 -e VLLM_LOGGING_LEVEL=DEBUG \
		-v "$MOUNT:/model:ro" -p "127.0.0.1:$PORT:8000" --shm-size 2g --cpus 4 --memory 24g --cap-drop ALL --security-opt no-new-privileges:true \
		"$IMAGE" "$INSIDE" --served-model-name "$name" --host 0.0.0.0 --port 8000 --language-model-only --enforce-eager \
		--gpu-memory-utilization "$share" --max-model-len "$len" --max-num-seqs 2 \
		--hf-overrides '{"head_dtype":"model"}' --quantization online --quantization-config "$q" >/dev/null || return 1
	local up=""
	for _ in $(seq 1 90); do
		speech_ok || { docker rm -f "$NAME" >/dev/null; die "the speech server stopped answering while $name loaded"; }
		curl -fsS "http://127.0.0.1:$PORT/health" >/dev/null 2>&1 && { up=yes; break; }
		[[ $(docker inspect -f '{{.State.Running}}' "$NAME") == true ]] || break
		sleep 8
	done
	docker logs "$NAME" > "$OUT/$name-$share-$len.log" 2>&1
	if [[ -z $up ]]; then
		say "$name at $share, $len tokens: did not start: $(grep -E 'Error|error:|out of memory|No available memory' "$OUT/$name-$share-$len.log" | tail -2 | cut -c1-300 | tr '\n' ' ')"
		docker rm -f "$NAME" >/dev/null; sleep 8; return 1
	fi
	say "$name at $share, $len tokens: started; GPU $(gpu)"
	grep -iE 'weights took|model loading took|KV cache|Selected .* for|Using .* for NVFP4|Resolved architecture|head dtype' "$OUT/$name-$share-$len.log" | cut -c1-260 | sort -u | head -20 >> "$OUT/summary.txt"
}
measure() {
	echo none-needed > "$OUT/token"; local t=$SECONDS
	node "$HERE/compare.mjs" --base-url "http://127.0.0.1:$PORT" --token-file "$OUT/token" --find "$1" --parallel 1 --out "$OUT/answers-elephant-vllm.jsonl" > "$OUT/compare-$1.txt" 2>&1 &
	local job=$!
	while kill -0 $job 2>/dev/null; do
		speech_ok || { kill $job; docker rm -f "$NAME" >/dev/null; die "the speech server stopped answering while $1 ran"; }
		sleep 15
	done
	tee -a "$OUT/summary.txt" < "$OUT/compare-$1.txt"; say "$1: $((SECONDS-t)) s in all; GPU $(gpu)"
	docker logs "$NAME" > "$OUT/$1-run.log" 2>&1; docker rm -f "$NAME" >/dev/null; sleep 8
}
# The first that starts is measured. 0.45 is the judge's own share; 0.48 uses memory that was free before.
for step in "elephant-1-w8 0.45 16384" "elephant-1-w8 0.48 16384" "elephant-1-mix 0.45 16384" "elephant-1-mix 0.48 16384" "elephant-1-w4 0.48 16384" "elephant-1-w4 0.48 10240"; do
	read -r n share len <<< "$step"
	case $n in *w8) q=$W8 ;; *mix) q=$MIX ;; *) q=$W4 ;; esac
	if try "$n" "$share" "$len" "$q"; then measure "$n"; exit 0; fi
done
say "no version fits beside the speech server"
