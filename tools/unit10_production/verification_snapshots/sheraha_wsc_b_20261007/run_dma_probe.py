#!/usr/bin/env python3
"""Run the unchanged input harness with an additional read-only DMA-start trace."""
import run_sprite
original_obs=run_sprite.obs
def obs():
    text=original_obs()+'\n'+(run_sprite.ROOT/'dma_observer.lua').read_text()
    assert 'emu.write' not in text
    return text
run_sprite.obs=obs
if __name__=='__main__':run_sprite.main()
