"""so os 10 segundos.   uso: dez.py <mp4>"""
import sys; SAI = sys.argv[1]; sys.argv = ['render.py', 'final', '.']
import render
if __name__ == '__main__': render.faz(SAI, render.q, [10 - (i + .5) / 60 for i in range(600)], 60)
