# Como eu peço uma arte ao Claude Code (visão de quem manda o prompt)

## Como funciona, em uma frase
Eu não abro Photoshop. Mando para o Claude Code os **dados, as fotos e o que eu quero**. Ele lê as regras do repositório, pensa a direção de arte, monta a peça **em camadas, por código** (Python), revisa e me devolve o PNG pronto no celular. Tudo fica salvo no GitHub (`guiolindo/Flyers`).

## O que já está pronto no repositório (ele lê sozinho)
| Arquivo | Para quê |
|---|---|
| `CLAUDE.md` | regras que não se negociam: hierarquia, lettering, corrigir antes de entregar, nunca inventar dado, "Preletor" e endereço com bairro |
| `docs/DIRETRIZES-DESIGN.md` | o meu gosto, aprendido com cada crítica (o que é "cara de Canva", "cara de IA", "exagerado") |
| `docs/CLIENTE-EXPANSAO.md` | endereço, pastor, cores e logos do cliente |
| `referencias/` | as artes de referência (nível a alcançar) e os meus flyers antigos |
| `docs/HISTORICO-E-FEEDBACK.md` | cada versão feita e o que eu achei dela |
| `assets/marca/` e `assets/camp/` | logos oficiais e material do evento |
| `assets/packs/` | ~6 GB do meu acervo: luz, fumaça, névoa, texturas, fontes e fotos de culto |
| `docs/PONTE-GPU.md` | uso do meu PC (RTX 2060) para render pesado: vídeo, animação, upscale |

## O que eu mando no prompt
1. **Tipo de peça e onde vai:** flyer de culto, story, feed, WhatsApp, projetor (1920×1080, fundo preto) ou vídeo/animação.
2. **Dados:** evento, data, hora, local, preletor ou preletora (e a função), tema, versículo. **Se faltar algo, eu aviso.** Ele não inventa: deixa `[DADO]`.
3. **Fotos:** as das pessoas (quanto melhor a foto, melhor a peça) e, se tiver, fotos do lugar ou do evento.
4. **Referência ou direção (opcional):** "na linha da Vigília", "repaginação", "do zero", "mais limpo"…
5. **O que NÃO pode:** valores, emoji, roupa de banho, foto proibida, crédito…

**Modelo de prompt:**
```
Faz o flyer do [culto/evento] de [dia, data] às [hora].
Preletor(a): [nome] — [função]. Tema: [tema] ([versículo]).
Local: [se não for o de sempre].
Fotos em anexo. Quero [story + feed + WhatsApp / projetor].
Direção: [referência ou "pensa do zero"]. Não pode: [restrições].
Pensa a direção de arte antes de produzir.
```

## O que ele faz (o processo)
1. **Lê as regras e as referências**, e olha de perto (com zoom) as artes de referência.
2. **Escreve a direção de arte** em `docs/direcao-arte/`: a ideia em uma frase, a hierarquia e **o porquê de cada elemento**. O que não tem motivo, não entra.
3. **Prepara as fotos:**
   - recorta (`recortar.py`);
   - trata a cor **de leve**, preservando a pele;
   - integra pela luz: contorno, light wrap, névoa, grão.
4. **Monta em camadas** (`compor_*.py`):
   - fundo com fotos reais e duotom;
   - pessoas;
   - **lettering** (letras moldadas, não só fonte digitada);
   - informações e logos;
   - acabamento (retícula, papel, grão).
5. **Revisa antes de me mandar:**
   - a arte inteira, em tamanho pequeno (leitura em 3 s) e com zoom;
   - rostos comparados com a foto original;
   - nada sobreposto sem querer, nada cortado, rodapé fora da área que o Instagram cobre.
6. **Entrega:**
   - PNG de cada formato (feed 1080×1350, story 1080×1920, **WhatsApp 1080×1080**, para aparecer inteiro na conversa);
   - camadas separadas e um `.md` de composição, se for para vídeo;
   - tudo salvo no GitHub.

## Como eu dou feedback
Direto e sincero ("tá com cara de Canva", "pele de morto", "sem hierarquia"). Ele corrige a peça **e** grava a lição em `docs/DIRETRIZES-DESIGN.md`, para não repetir na próxima.

## Limites que eu já conheço
- **Mão livre:** ele não desenha lettering à mão livre como um ilustrador. Se eu quiser isso, desenho no celular, mando a foto e ele vetoriza e integra na arte.
- **Licenças:** fontes e packs com licença de "uso pessoal" precisam ser conferidos antes de ir para arte de cliente.
- **Memória:** o container da sessão é apagado, então o que importa **tem que estar no GitHub**. A próxima sessão começa lendo o `CLAUDE.md`.
