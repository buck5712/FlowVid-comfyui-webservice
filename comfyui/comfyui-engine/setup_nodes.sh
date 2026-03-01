#!/bin/bash

# ComfyUI Custom Nodes Installer
# Generated automatically based on current environment

NODES_DIR="ComfyUI/custom_nodes"
mkdir -p $NODES_DIR
cd $NODES_DIR

echo "Installing Custom Nodes..."

# List of repositories
git clone https://github.com/Kosinkadink/ComfyUI-AnimateDiff-Evolved.git
git clone https://github.com/ltdrdata/ComfyUI-Manager.git
git clone https://github.com/ltdrdata/ComfyUI-Impact-Subpack.git
git clone https://github.com/ltdrdata/ComfyUI-Inspire-Pack.git
git clone https://github.com/melMass/comfy_mtb.git
git clone https://github.com/huchenlei/ComfyUI-layerdiffuse.git
git clone https://github.com/rgthree/rgthree-comfy.git
git clone https://github.com/twri/sdxl_prompt_styler.git
git clone https://github.com/crystian/ComfyUI-Crystools.git
git clone https://github.com/shiimizu/ComfyUI_smZNodes.git
git clone https://github.com/cubiq/ComfyUI_IPAdapter_plus.git
git clone https://github.com/mcmonkeyprojects/sd-dynamic-thresholding.git
git clone https://github.com/ssitu/ComfyUI_UltimateSDUpscale.git
git clone https://github.com/welltop-cn/ComfyUI-TeaCache.git
git clone https://github.com/ltdrdata/ComfyUI-Impact-Pack.git
git clone https://github.com/bash-j/mikey_nodes.git
git clone https://github.com/WASasquatch/was-node-suite-comfyui.git
git clone https://github.com/pythongosssss/ComfyUI-Custom-Scripts.git
git clone https://github.com/SLAPaper/ComfyUI-Image-Selector.git
git clone https://github.com/Fannovel16/comfyui_controlnet_aux.git
git clone https://github.com/pythongosssss/ComfyUI-WD14-Tagger.git
git clone https://github.com/cubiq/ComfyUI_FaceAnalysis.git
git clone https://github.com/city96/ComfyUI-GGUF.git
git clone https://github.com/kijai/ComfyUI-KJNodes.git
git clone https://github.com/Gourieff/ComfyUI-ReActor.git
git clone https://github.com/chrisgoringe/cg-use-everywhere.git
git clone https://github.com/Kosinkadink/ComfyUI-Advanced-ControlNet.git
git clone https://github.com/FizzleDorf/ComfyUI_FizzNodes.git
git clone https://github.com/cubiq/PuLID_ComfyUI.git
git clone https://github.com/jags111/efficiency-nodes-comfyui.git
git clone https://github.com/cubiq/ComfyUI_essentials.git
git clone https://github.com/yolain/ComfyUI-Easy-Use.git
git clone https://github.com/cubiq/ComfyUI_InstantID.git
git clone https://github.com/Fannovel16/ComfyUI-Frame-Interpolation.git
git clone https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite.git
git clone https://github.com/nunchaku-tech/ComfyUI-nunchaku.git
git clone https://github.com/florestefano1975/comfyui-portrait-master.git

# Handle nodes with potential access issues or local folders
# - comfyui-various
# - Comfyui-SecNodes
# - ComfyUI-Ovi
# - ComfyUI_Comfyroll_CustomNodes

echo "Installation complete. Please check for any errors."

