# Processo técnico

## Preparar o ambiente (container novo)

```bash
pip install "rembg[cpu]"                       # recorte de pessoas (baixa o modelo birefnet ~1 GB na 1ª vez)
mkdir -p ~/.local/share/fonts
find assets/packs/pack-fontes-photoshop -name "*.ttf" -exec cp {} ~/.local/share/fonts/ \;
cp "assets/packs/Acervo pessoal/Fontes/extraidas/"* ~/.local/share/fonts/
fc-cache -f
```
Playwright/Chromium já vem no ambiente (`NODE_PATH=$(npm root -g) node render.js ...`).

## Pipeline atual (composição em camadas, Python/PIL/numpy)

1. **Recorte:** `python3 recortar.py foto.jpg saida.png [altura_de_corte]`
   (altura de corte tira mesa/púlpito à frente da pessoa).
2. **Ampliar se a foto for pequena:** 2× LANCZOS + UnsharpMask (ver histórico do Vitor).
3. **Tratar cor/borda:** `python3 tratar_foto.py recorte.png tratado.png`
   (tira franja, véu dos cachos, azul do cabelo/camisa; aquece; curva S).
4. **Compor:** script `compor_*.py` por arte (modelo mais recente e aprovado:
   `compor_vitor_v5.py`). Camadas com modos normal/tela/multiplicar, máscaras radiais,
   duotom, retícula, grão e cor final. Saída 2160×2700.
5. **Revisar** a imagem gerada (inteira e recortes ampliados) e **corrigir antes de entregar**:
   colisões de texto, cortes na borda, contraste do texto, corte reto da foto, franjas.

Pipeline antigo (HTML + `render.js`): `flyer.html`, `culto-14nov*.html`, `tema.html`. Útil para
textos/posicionamento rápido; o resultado tende a "cara de Canva". Preferir composição em camadas.

## Packs e acervo

`assets/packs/` (índice em `assets/packs/LEIA-ME.md`): overlays de luz, fumaça, névoa, texturas,
fontes e o **acervo pessoal** do Guilherme (fotos de culto, fundos, elementos, fontes).
São cópias de trabalho (1600 px). Originais em alta: PC do Guilherme `D:\DESIGNER`.
Licença Resource Boy: uso em artes ok, **não redistribuir** — o repositório é privado.
Folhas de miniaturas: `assets/packs/_miniaturas/` (`python3 packs_miniaturas.py`).

## Trazer arquivos do PC do Guilherme

O Remote Control de pasta não funcionou nesta conta. O que funciona é túnel:
```
cd /d D:\DESIGNER
py -m http.server 8000 --bind 127.0.0.1
cloudflared-windows-amd64.exe tunnel --url http://localhost:8000
```
Ele manda o link `*.trycloudflare.com`; listar e baixar com scripts em Python (listar índice
recursivamente, baixar, reduzir para 1600 px). Pedir para fechar o túnel ao terminar.
Drive público também funciona (`embeddedfolderview` + `drive.usercontent.google.com`).

## Git

- Trabalhar e dar push na branch da sessão. Packs grandes já foram enviados com autorização.
- Se o modo automático bloquear push de packs, pedir ao Guilherme para aprovar.
