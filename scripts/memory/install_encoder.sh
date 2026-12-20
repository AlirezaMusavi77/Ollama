#!/usr/bin/env bash
# Run inside the existing WebUI container, providing requirements-cpu.txt as $1.
set -euo pipefail
umask 077
dest=/app/backend/data/e5-small-614241f
test ! -e "$dest" || { echo 'Target already exists. Verify it before proceeding.' >&2; exit 1; }
grep -qw avx512_vnni /proc/cpuinfo
tmp=$(mktemp -d /app/backend/data/e5-build.XXXXXXXX)
echo "Staging under $tmp"
url=https://huggingface.co/intfloat/multilingual-e5-small/resolve/614241f622f53c4eeff9890bdc4f31cfecc418b3
for f in tokenizer.json onnx/model_qint8_avx512_vnni.onnx; do
    curl -fsSL --retry 2 --max-time 240 "$url/$f" -o "$tmp/${f##*/}"
done
(cd "$tmp" && sha256sum -c - <<'SUMS'
dd476dd0c2514e9b9be83aeb3853fac0763e0bdf4a71645407587d77c48a2d88  model_qint8_avx512_vnni.onnx
0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39  tokenizer.json
SUMS
)
python -m pip --isolated install --disable-pip-version-check --no-cache-dir \
    --target "$tmp/lib" --only-binary=:all: --no-deps --require-hashes -r "$1"
PYTHONPATH="$tmp/lib" python -c 'import onnxruntime, numpy, tokenizers'
mv -T --no-clobber "$tmp" "$dest"
test ! -e "$tmp"
