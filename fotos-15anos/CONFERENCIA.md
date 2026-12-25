# Conferência das 295, uma foto por vez (aberta sozinha, grande, com a original ao lado)

Régua tirada das 15 referências do Guilherme. A foto só passa se todas forem "sim":
1. Pessoa e **tudo que ela segura** (buquê, taça, mão, óculos) nítidos e iguais à original.
2. O fundo está mais calmo que a pessoa (nem parede clara, nem cor gritando).
3. Uma luz e uma cor só na foto inteira; nenhum contorno, aura ou recorte aparecendo.
4. Pele com textura e tom de verdade: nem estourada, nem laranja, nem cinza.
5. Preto com detalhe (cabelo, terno); contraste sem exagero.
6. Vestido rosa em destaque, com brilho, sem virar neon.
7. Nenhuma distração fácil de tirar (ponto de laser no rosto, por exemplo).

Só entra aqui a foto que foi realmente aberta. Formato: número · ok ou o que foi corrigido.

- DSCN0695 · luz vermelha na testa do pai: cor tirada; conferir na versão final
- DSCN0696 · ok
- DSCN0697 · ok
- DSCN0698 · ok; pontinho de laser na testa do pai: tirado
- DSCN0699 · ok
- DSCN0701 · ok; pontinho de laser na testa do convidado: tirado
- DSCN0702 · luz vermelha no queixo e pescoço dela: tirada
- DSCN0703 · ok (foco já veio suave da câmera)
- DSCN0704 · ok
- DSCN0707 · contorno claro na parede em volta dos convidados: tirado; rosto dos convidados clareado
- DSCN0709 · ok
- IMG_6703, 6706, 6707, 6710 · refeitas direto da original; conferir na versão final
- IMG_7129 · buquê borrado: refeita da original, flores nítidas

## Ambiente e decoração (31), receita própria de cada uma em `cenas.json`
Todas abertas sozinhas, original e editada. Luz no assunto, fundo recuado, branco acertado, reflexo de laser retirado.
- 6702 6703 6706 6707 6710 6711 6712 6723 6727 6728 6732 6736 6738 6739 6742 6750 6751 6772 6775 6777 6786 6791 6793 6797 6822 6825 6830 6839 6840 6842 6843 · ok em tamanho de tela; falta olhar o arquivo final em 100%
- Erros pegos nesta passada: alface cinza (6772), cabelo esverdeado (6775), verde na toalha (6777) e no topo do bolo (6842), cadeira do canto (6791), foto torta (6843)
- 6732 tremida na câmera

## Causa dos erros nas fotos com gente
A máscara automática de "quem é o foco" está errada em várias (0707 pega convidados, 0704 corta o menino, 7114 sem o tronco, 7129 sem as flores). O foco passa a ser marcado foto por foto.

## Com gente, foco marcado à mão (em `unico.json`)
- DSCN0704, DSCN0707, IMG_7114, IMG_7129 · abertas grandes, amostra enviada ao Guilherme
- IMG_6905, DSCN0698 · abertas; ainda sem foco marcado à mão
- Restante das fotos com gente: **ainda não conferido uma a uma**

## 25/12, fotos com gente: ferramentas novas
- Guilherme viu **brilho em volta das pessoas**: a luz da frente vazava do contorno. Agora termina na borda, o contorno vem do `recorte.py` (BiRefNet retrato, roda local) e `halo.py` mede a sobra de luz em cada foto (6816: 16% -> 6%).
- Balanço de branco, curva, luz da frente, tom de pele e fumaça calculados por foto; ajuste à mão em `unico.json`.
- 7084 · fumaça deixava o cabelo azulado e recortado: corrigido
- Abertas grandes, com o contorno novo, e boas: DSCN0696 0697 0698 0699 0701 0702 0703 0704 0707, IMG_6715 6774 6801 6805 6808 6815 6816 6818 6846 6848 6850 7084 7114
- DSCN0701 · traço de laser no braço ficou bem mais fraco, não some todo
- DSCN0704 · triângulo escuro no braço dela (marcação minha torta): corrigido
- DSCN0697 · emenda na bochecha: corrigida
- DSCN0695 · limpeza do laser alisava a testa do pai: agora tira só a cor
- IMG_6829 · decoração escura demais: refeita
- IMG_6811 · correção de fumaça onde não havia fumaça: desligada fora da pista
- **Erro de cor no álbum todo, achado na 6862:** o balanço de branco automático tomava roupa clara colorida por branco (terninho rosa ficava com manchas verdes). Agora a referência é a pele do rosto, e a cor da edição antiga só vale no vestido dela. `mancha.py` mede isso. Todas as com gente foram refeitas depois dessa correção.
- IMG_6829 · quase toda decoração: passou para receita própria em `cenas.json`
- IMG_6852 6856 6860 6862 6863 6868 6873 · abertas; conferir de novo com a cor corrigida
- IMG_6863 · suave de foco já na câmera
- IMG_6871 · mancha verde de laser no rosto à esquerda, a conferir
- **Vestido dela:** estava rosa-chiclete e a cor vazava para a roupa dos pais. Agora sai da cor original, só um pouco mais viva.
- **Fotos posadas:** fundo escurece menos que na valsa, porque a decoração faz parte da foto.
- Abertas depois dessa correção: 6871 (aura que eu criei em volta da moça: tirada), 6876 (moça da direita clareada), 6882, 6886 e 6899 (laser na parede), 6889, 6892 (laser no cabelo), 6894, 6900 (laser nas flores), 7129

### Segunda leva (abertas uma a uma, com a original ao lado)
- Boas sem retoque extra: 6902 6905 6907 6909 6917 6918 6924 6929 6935 6938 6949 6952 6953 6959 6970 6971 6980 6985
- Laser retirado ou bem reduzido: 6908 (calça do pai), 6912 (paletó, sobra um verde bem fraco), 6921 (ombro e manga), 6928 e 6934 (ombro), 6930, 6939 e 6961 (saia), 6941 (testa), 6943 (tênis), 6946 e 6947 (cabelo branco), 6956 (pescoço), 6960 (testa), 6962 (ombro e saia), 6966 (pescoço), 6968 (testa e cabelo)
- 6976, 6986 · quem está com o microfone estava no escuro: clareado
- 6987, 6808 · lâmpada acesa ficava cinza ao escurecer o fundo: corrigido no motor, vale para todas
- 6963, 6985, 6987 · suaves ou tremidas já na câmera
- 6905 · luz verde da festa no vestido da mãe, igual à original; a decidir se tiro

### Valsa com o pai (abertas uma a uma)
- Boas: 6989 6990 6991 6992 6999 7009 7029 7032
- 6996 6998 7005 7017 · a limpeza de fumaça era forte demais e endurecia a pele e o tecido: suavizada (vale para todas)
- 6993 7027 7036 7039 · parte da mãe, ao fundo, estava marcada como foco: corrigido
- 7012 · luzes coloridas da festa no paletó: ficam, fazem parte da cena
- 7023 · ponto vermelho de laser na nuca do pai: a conferir

### Valsa com convidados, buquê e colar (abertas uma a uma)
- Boas: 7042 7045 7049 7053 7056 7061 7062 7067 7078 7100 7108 7137 7139 7145
- Convidado do fundo estava marcado como foco (pai, mãe, moça do microfone): corrigido em 7040 7046 7060 7066 7071 7072 7074 7092 7120 7123 7127
- 7050 7059 · laser no rosto dela: tirado ou bem reduzido. 7023 · ponto vermelho na nuca do pai: bem reduzido
- 7054 · cabelo dela fora da marcação: corrigido
- 7106 · o menino que dança estava apagado: clareado. 7134 7144 · rosto do pai no escuro: clareado
- 7132 · estrela de luz estava cinza: voltou a brilhar; buquê clareado. 7142 · flores clareadas
- 7149 · mancha escura no paletó do pai: corrigida
- 7056 7061 7106 7134 · suaves ou tremidas já na câmera
- Motor: duas marcações cruzadas se anulavam e deixavam tira clara; corrigido

### Colar, dança livre e painel (abertas uma a uma)
- Boas: 7151 7156 7164 7171 7175 7186 7188 7196 7199 7200 7203 7204 7205 7211 7212 7215
- Convidado do fundo marcado pela metade: corrigido em 7154 7157 7159 7166 7170 7180 7184 7190
- 7181 7187 · avó estava apagada: clareada
- 7191 · luz do palco ficava cinza; 7207 7217 · laser na roupa; 7210 · luz roxa no rosto dela: ajustadas

### Painel, segunda parte (abertas uma a uma)
- Boas: 7221 7227 7228 7230 7232 7234 7235 7237 7238 7240 7243 7244 7248 7250 7251 7253 7256 7258 7260 7263 7264 7265 7271 7274 7276 7278
- 7219 7223 · neon do "15" ficava cinza: branco de volta (vale para todas). 7225 7247 7277 · luz roxa no rosto ou no cabelo: tirada ou reduzida
- 7270 · mancha clara no cilindro da mesa, da minha marcação: a mesa inteira passou a contar como foco
- 7244 · riscos de luz no vestido já vieram da câmera (tremida)
- Boas: 7281 7282 7286 7290 7293 7295 7296 7298 7299 7301 7303 7304 7305 7307 7308 7310
- Boas: 7311 7314 7317 7324 7329 7330 7334 7335 7338 7339
- 7320 7321 7322 7323 · plateia: metade das pessoas ficava no escuro; agora todas contam como foco
- 7326 7327 · mesa do bolo marcada pela metade: corrigida
- 7335 · desfocada já na câmera
- Boas: 7342 7345 7346 7351 7353 7355 7358 7360 7363 7364 7365 7367 7369 7370
- 7341 · laser verde no braço da moça; 7356 · lâmpada do fundo cinza: corrigidas

### Jardim, sinuca e deck (últimas, abertas uma a uma)
- Boas: 7373 7375 7377 7378 7379 7393 7398 7399 7400
- Sinuca 7381 7382 7385 7387 7388 7390 7391 · mesa e bolas estavam apagadas: clareadas; furos e manchas da parede apagados; linha clara no contorno (7390 7391): tirada
- 7355 · lâmpada do fundo cinza: branca (o motor agora olha a original para saber o que é luz acesa)

### Erro de processo: marcação na foto errada
Ao abrir várias seguidas, troquei números e apliquei correção na foto vizinha (7270/7271, 7277/7278, 7355/7356, sinuca, 6931/6934, 6953/6956). Tudo realocado depois de conferir as 93 fotos marcadas em folhas com número e desenho da marca.
**Regra:** a imagem de conferência leva o número carimbado (`ferramentas/uma.py`) e, no fim de cada leva, rodar `ferramentas/audita.py`.

**As 263 com gente foram abertas ao menos uma vez.** Falta: abrir os arquivos finais em tamanho real e refazer as especiais.

### Conferência final em 100% (arquivo de entrega)
As 295 vistas em tamanho real: foto inteira, rosto principal e um trecho de contorno ou retoque (`ferramentas/perto100.py`). Não é cada pixel de cada foto.
- Corrigidas: luz de laser no rosto ou na pele (6905 6996 6998 7012 7027 7039 7042 7045 7046 7056 7072 7100 7132 7144 7180 7207 7256 7338 7341), olho vermelho de flash (7159 7164 7170 7171 7290), mão dela escura (7066), borda da mesa cortada (7385), rosto escuro (6775)
- Sobra um pouco de cor de perto em 7012 7132 7144 7056 7338

### Especiais refeitas a partir das fotos novas (21 em cor, 15 em preto e branco)
- 7377 · o braço dela se dissolvia na névoa (defeito que já existia na versão anterior): corrigido com o contorno novo
- 7129 · buquê nítido também na especial. 7191 · realce do rosa pegava o cabelo: desligado nela
- Vestido: um tom só e mais vida, sem neon (`vivo` em `luz.py`). As 11 sem luz construída mantêm o mesmo corte de antes
- 7139 · laser na testa dela: tirado no álbum e na especial
