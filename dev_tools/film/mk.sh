#!/bin/bash
# puts the scene scripts together: the helpers first, then the scenes (the shop's helpers for the home scenes too, the fighter for the bosses)
cd "$(dirname "$0")"
for n in play bench shop table fight dig title; do cat head.gd $n.gd > x_$n.gd; done
(cat head.gd; sed -n 1,21p shop.gd; cat home.gd) > x_home.gd
(cat head.gd; sed -n 1,78p fight.gd; cat boss.gd) > x_boss.gd
