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
speech() { timeout 25 docker exec -i "$VOXTRAL" curl -sS -o /dev/null -w '%{http_code} %{time_total}' --max-time 20 -F model=voxtral-mini-4b-realtime \
	-F 'file=@-;filename=tone.wav;type=audio/wav' http://127.0.0.1:8000/v1/audio/transcriptions < "$OUT/tone.wav" 2>/dev/null; }
# A probe is good if it answers within 5 s. Two bad ones in a row end the test, and so does the time limit.
bad=0; LIMIT=${LIMIT:-4500}
good() { [[ $1 == 200* ]] && awk -v t="${1#200 }" 'BEGIN { exit !(t < 5) }'; }
speech_ok() {
	local r; r=$(speech); if good "$r"; then bad=0; r="ok $r"; else bad=$((bad+1)); r="BAD $r"; fi
	echo "$(date -u +%H:%M:%S) $r" >> "$OUT/speech.txt"
	why_stop="the speech server stopped answering"; (( bad < 2 )) || return 1
	why_stop="main memory ran low"; [[ ! -e $OUT/lowram ]] || return 1
	why_stop="time limit reached"; (( SECONDS < LIMIT ))
}

docker image inspect "$IMAGE" >/dev/null 2>&1 || die "no image $IMAGE on this machine"
[[ $(docker inspect -f '{{.State.Running}}' "$GRANITE") == true ]] || die "$GRANITE is not running"
docker inspect "$NAME" >/dev/null 2>&1 && die "a container named $NAME exists already"
python3 -c 'import json,sys; c=json.load(open(sys.argv[1])); assert c["modeling_overrides"]["readout"]=="slot_lm"; assert "quantization_config" not in c' "$MODEL/config.json" || die "MODEL must hold the original baselabs/elephant-1"
VOX=$(inspect "$VOXTRAL") || die "no container $VOXTRAL"
good "$(speech)" || die "the speech server does not answer well before the test, so nothing was touched"
for c in node curl python3 awk timeout setsid; do command -v $c >/dev/null || die "$c is missing"; done
curl -s "http://127.0.0.1:$PORT/" >/dev/null; [[ $? == 7 ]] || die "port $PORT is in use"
[[ -z $(find -L "$MODEL" -maxdepth 1 -type f ! -perm -o=r | head -1) ]] || die "the model files must be readable by all: the container has no special rights"
say "before: GPU total/used/free MiB $(gpu); speech $(speech)"

# A Hugging Face cache folder holds links to ../../blobs, so the whole cache entry has to be mounted for them to work.
MOUNT=$MODEL; INSIDE=/model
if [[ -n $(find "$MODEL" -maxdepth 1 -type l | head -1) ]]; then MOUNT=$(cd "$MODEL/../.." && pwd); INSIDE=/model${MODEL#"$MOUNT"}; fi

# Main memory: below 2.5 GB available on the machine, only the test container is removed.
ram() { awk '/^MemAvailable/ { print int($2/1024) }' /proc/meminfo; }
watch_ram() { while sleep 1; do (( $(ram) < 2500 )) && { touch "$OUT/lowram"; say "main memory low ($(ram) MB): test container removed"; docker rm -f "$NAME" >/dev/null 2>&1; break; }; done; }
rm -f "$OUT/lowram"; [[ $(ram) =~ ^[0-9]+$ ]] && (( $(ram) > 10000 )) || die "less than 10 GB of main memory available"
WATCH=""
restore() { # nothing interrupts it, and it starts the judge again until it answers three times in a row
	trap '' INT TERM HUP; trap - EXIT
	[[ -n $WATCH ]] && kill "$WATCH" 2>/dev/null
	docker rm -f "$NAME" >/dev/null 2>&1; sleep 8
	local fine=0
	for _ in $(seq 1 180); do
		docker inspect "$NAME" >/dev/null 2>&1 && docker rm -f "$NAME" >/dev/null 2>&1
		[[ $(docker inspect -f '{{.State.Running}}' "$GRANITE") == true ]] || { fine=0; docker start "$GRANITE" >/dev/null 2>&1; }
		if timeout 10 docker exec "$GRANITE" curl -fsS http://127.0.0.1:8000/health >/dev/null 2>&1; then fine=$((fine+1)); else fine=0; fi
		(( fine >= 3 )) && break; sleep 5
	done
	(( fine >= 3 )) && say "after: judge is back" || say "JUDGE IS NOT BACK: start $GRANITE by hand"
	say "GPU $(gpu); speech $(speech)"
	[[ $(inspect "$VOXTRAL") == "$VOX" ]] && say "speech server: same container, never restarted" || say "SPEECH SERVER CHANGED: $VOX -> $(inspect "$VOXTRAL")"
	say "speech probes: $(grep -c ' ok ' "$OUT/speech.txt" 2>/dev/null || true) good, $(grep -c ' BAD ' "$OUT/speech.txt" 2>/dev/null || true) bad"
	(( fine >= 3 )) || exit 1
}
trap restore EXIT; trap 'exit 130' INT TERM HUP
(trap '' INT TERM HUP; exec setsid -w docker stop -t 30 "$GRANITE") >/dev/null || die "could not stop $GRANITE"
sleep 8; say "judge stopped: GPU $(gpu); main memory available $(ram) MB"
watch_ram & WATCH=$!

E8='{"weight":"fp8_per_channel_static","activation":null}'
# Exact layer names: a wider pattern also matches the attention module itself, which vLLM refuses.
ATT='re:.*layers\\.\\d+\\.(self_attn|linear_attn)\\.(qkv_proj|o_proj|in_proj_qkvz|out_proj)$'; MLP='re:.*layers\\.\\d+\\.mlp\\.(gate_up_proj|down_proj)$'
W8="{\"targets\":{\"$ATT\":$E8,\"$MLP\":$E8,\"re:.*lm_head\$\":$E8}}"                    # all 8-bit
MIX="{\"targets\":{\"$ATT\":$E8,\"$MLP\":\"nvfp4_weight_only\"}}"                          # 4-bit MLP, 8-bit attention, full answer layer
W4="{\"targets\":{\"$ATT\":\"nvfp4_weight_only\",\"$MLP\":\"nvfp4_weight_only\"}}"         # 4-bit, full answer layer

try() { # name, share of the card, context length, quantization
	local name=$1 share=$2 len=$3 q=$4 total used free head=()
	# vLLM runs the answer layer in 32-bit arithmetic, except when that layer is quantized itself
	[[ $name == *w8 ]] && head=(--hf-overrides '{"head_dtype":"model"}')
	IFS=', ' read -r total used free <<< "$(gpu)"
	[[ $total =~ ^[0-9]+$ && $free =~ ^[0-9]+$ ]] || die "nvidia-smi gives no memory figures"
	if (( free < $(python3 -c "print(int($total*$share)+300)") )); then say "$name at $share: only $free MiB free, skipped"; return 1; fi
	docker run -d --name "$NAME" --runtime nvidia -e NVIDIA_VISIBLE_DEVICES="${GPU:-all}" -e HF_HUB_OFFLINE=1 -e VLLM_LOGGING_LEVEL=DEBUG \
		-v "$MOUNT:/model:ro" -p "127.0.0.1:$PORT:8000" --shm-size 2g --cpus 4 --memory 12g --memory-swap 12g --oom-score-adj 1000 --cap-drop ALL --security-opt no-new-privileges:true \
		"$IMAGE" "$INSIDE" --served-model-name "$name" --host 0.0.0.0 --port 8000 --language-model-only --safetensors-load-strategy lazy --enforce-eager \
		--gpu-memory-utilization "$share" --max-model-len "$len" --max-num-seqs 2 \
		"${head[@]}" --quantization online --quantization-config "$q" >/dev/null || { say "$name: docker could not run it"; docker rm -f "$NAME" >/dev/null 2>&1; return 1; }
	local up=""
	for _ in $(seq 1 90); do
		speech_ok || { docker rm -f "$NAME" >/dev/null; die "$why_stop while $name loaded"; }
		curl -fsS "http://127.0.0.1:$PORT/health" >/dev/null 2>&1 && { up=yes; break; }
		[[ $(docker inspect -f '{{.State.Running}}' "$NAME") == true ]] || break
		sleep 8
	done
	docker logs "$NAME" > "$OUT/$name-$share-$len.log" 2>&1
	docker stats --no-stream --format 'main memory of the test container {{.MemUsage}}' "$NAME" 2>/dev/null | tee -a "$OUT/summary.txt"
	if [[ -z $up ]]; then
		say "$name ended: $(docker inspect -f 'killed for memory {{.State.OOMKilled}}, exit code {{.State.ExitCode}}' "$NAME" 2>&1 | head -1)"
		[[ -e $OUT/lowram ]] && die "main memory ran low while $name loaded"
		local why; why=$(grep -hoE '[A-Za-z_.]*(Error|Exception): .*' "$OUT/$name-$share-$len.log" | grep -v 'Engine core init' | awk '!seen[$0]++' | head -3 | cut -c1-500)
		say "$name at $share, $len tokens: did not start: ${why:-no error line, see the log}"
		[[ $why =~ out\ of\ memory|[Mm]emory|KV\ cache ]] || broken=$name # more memory would not help: skip its other tries
		docker rm -f "$NAME" >/dev/null; sleep 8; return 1
	fi
	say "$name at $share, $len tokens: started; GPU $(gpu)"
	grep -iE 'weights took|model loading took|KV cache|Selected .* for|Using .* for NVFP4|Resolved architecture|head dtype' "$OUT/$name-$share-$len.log" | cut -c1-260 | sort -u | head -20 >> "$OUT/summary.txt"
	return 0
}
measure() {
	echo none-needed > "$OUT/token"; local t=$SECONDS
	node "$HERE/compare.mjs" --base-url "http://127.0.0.1:$PORT" --token-file "$OUT/token" --find "$1" --parallel 1 --out "$OUT/answers-$1-$2.jsonl" > "$OUT/compare-$1.txt" 2>&1 &
	local job=$! why_stop=""
	while kill -0 $job 2>/dev/null; do
		speech_ok || { kill $job; docker rm -f "$NAME" >/dev/null; die "$why_stop while $1 ran"; }
		sleep 15
	done
	[[ -e $OUT/lowram ]] && die "main memory ran low while $1 ran"
	wait $job || say "compare.mjs ended with an error"
	tee -a "$OUT/summary.txt" < "$OUT/compare-$1.txt"; say "$1: $((SECONDS-t)) s in all; GPU $(gpu)"
	docker logs "$NAME" > "$OUT/$1-run.log" 2>&1; grep -q "^$1 done: 674 sent, 0 failed" "$OUT/compare-$1.txt"; local whole=$?; docker rm -f "$NAME" >/dev/null; sleep 8; return $whole
}
# The first that starts is measured. 0.45 is the judge's own share; 0.48 uses memory that was free before.
for step in "elephant-1-w8 0.45 16384" "elephant-1-w8 0.48 16384" "elephant-1-mix 0.45 16384" "elephant-1-mix 0.48 16384" "elephant-1-w4 0.48 16384" "elephant-1-w4 0.48 10240"; do
	read -r n share len <<< "$step"; [[ $n == "${broken:-}" ]] && continue
	case $n in *w8) q=$W8 ;; *mix) q=$MIX ;; *) q=$W4 ;; esac
	if try "$n" "$share" "$len" "$q"; then measure "$n" "$share" && exit 0; say "$n: not a whole run"; fi
done
say "no version fits beside the speech server and answers every case"
