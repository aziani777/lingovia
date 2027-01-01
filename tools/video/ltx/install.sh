export HF_HUB_ENABLE_HF_TRANSFER=0
cd /workspace; command -v uv || (curl -LsSf https://astral.sh/uv/install.sh | sh); export PATH=$HOME/.local/bin:$PATH
apt-get install -y -qq ffmpeg > /dev/null 2>&1
[ -d LTX-2 ] || git clone -q https://github.com/Lightricks/LTX-2.git
cd LTX-2 && uv venv -q --python 3.11 && . .venv/bin/activate && uv pip install -q -e packages/ltx-core -e packages/ltx-pipelines -e packages/ltx-trainer "huggingface_hub[cli]"
mkdir -p /workspace/w /workspace/in /workspace/out && cd /workspace/w
hf download Lightricks/LTX-2.3 ltx-2.3-22b-distilled-1.1.safetensors ltx-2.3-spatial-upscaler-x2-1.1.safetensors --local-dir . > /dev/null 2>&1; echo BASE $?
hf download google/gemma-3-12b-it --local-dir gemma > /dev/null 2>&1; echo GEMMA $?
echo INSTALL_DONE
