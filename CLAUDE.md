# Flyers — Guilherme (designer) / cliente Expansão (IPDA Nova Contagem)

Repositório de artes de divulgação (flyers de culto) feitas para o Guilherme, que atende o
**Ministério Jovem Expansão – Setorial Nova Contagem (Igreja Pentecostal Deus é Amor)**.
O Guilherme acompanha quase sempre **pelo celular**: entregue sempre **PNG pronto para postar**
(nunca PSD para ele finalizar) e mande a imagem pelo chat.

## Leia antes de qualquer arte

0. `docs/COMO-PEDIR-UMA-ARTE.md` — visão geral do fluxo (o que o Guilherme manda, o que você entrega).

1. `docs/DIRETRIZES-DESIGN.md` — o que o Guilherme considera arte boa, erros já cometidos, regras.
2. `docs/CLIENTE-EXPANSAO.md` — dados fixos do cliente (endereço, pastor, cores, logos).
3. `referencias/LEIA-ME.md` — as 9 artes de referência e o que tirar de cada uma.
   `referencias/guilherme/LEIA-ME.md` — flyers antigos do Guilherme: estilo e rodapé que o público conhece.
4. `docs/PROCESSO-TECNICO.md` — como produzir (recorte, tratamento, composição em camadas, render).
5. `docs/HISTORICO-E-FEEDBACK.md` — cada versão feita e o que o Guilherme disse dela.
6. `docs/ARQUIVOS.md` — mapa do repositório (o que é cada arquivo/pasta).
7. `docs/PONTE-GPU.md` — usar o PC dele (RTX 2060) para render pesado via `ponte.py` (chave só em `PONTE_CHAVE`, nunca no repo).
8. `docs/EVENTO-EXPANSAO-CAMP-2026.md` — regras do Camp (4–6/12): fotos, paleta, fontes, contatos.
9. `docs/PONTE-CAMERA.md` — fotos da Nikon dele ao vivo no Camp (link/senha temporários, nunca no repo) + `camp/fotos/tratar.py`.

O skill `.claude/skills/flyer-eventos/SKILL.md` é o guia genérico de flyer; os docs acima
**prevalecem** sobre ele quando houver conflito.

## Regras que não se negociam

- **Hierarquia visual primeiro**: um único elemento dominante; o olho tem que saber para onde ir.
- **Título é lettering, não fonte digitada**: letras moldadas para a arte (ver diretrizes).
- **Revise e corrija antes de entregar.** Se você notou um problema, conserte; não entregue
  listando defeitos para o Guilherme resolver.
- **Redesign de verdade** quando pedido: não repita o fundo/estilo das últimas artes.
- **Nunca invente** data, horário, nome, tema ou endereço. Falta dado → marcador `[DADO]` e avise.
- Termos: use **"Preletor"/"Preletora"** (não "Pregador"). Endereço sempre com **bairro**.
- Tudo que importa vai para o GitHub (branch de trabalho), inclusive referências e packs:
  o container da sessão é apagado.
