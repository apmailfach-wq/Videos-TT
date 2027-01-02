#!/bin/bash
cd "$(dirname "$0")/../../build/insp" && rm -f vor/*; P=venv/bin/python
for k in 0 1; do timeout 170 $P ../../src/inspektor/film2.py $PWD/vor $k 2 "$1" 2>&1 | grep -E "BILD|AUGE|Error|line [0-9]" & done; wait
$P - <<'P'
import glob
from PIL import Image
F=sorted(glob.glob('vor/v*.png')); w=300; im=Image.new('RGB',(w*min(6,len(F)),534*-(-len(F)//6)))
for i,f in enumerate(F): im.paste(Image.open(f).convert('RGB').resize((w,534)),(i%6*w,i//6*534))
im.save('v.jpg')
P
