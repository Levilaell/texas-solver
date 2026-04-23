# TexasSolver — uso headless

Fork enxuto do [TexasSolver](https://github.com/bupticybee/TexasSolver) sem GUI.
Roda direto via `solve.py`: você aponta um `.txt` de configuração e o solver
escreve a estratégia num `.json`.

## Estrutura

```
.
├── CMakeLists.txt      # build do binário console (Qt5::Core + OpenMP)
├── solve.py            # wrapper Python
├── src/ include/       # código C++ do solver
└── resources/
    ├── compairer/      # tabelas de avaliação de mão (obrigatório)
    ├── gametree/       # árvores de exemplo
    ├── text/           # configs de exemplo
    ├── yamls/          # regras de exemplo
    └── outputs/        # saída padrão de logs
```

## Pré-requisitos

### Linux (Ubuntu/Debian/WSL)

```bash
sudo apt-get update
sudo apt-get install -y qtbase5-dev cmake build-essential libomp-dev
```

### Google Colab

Mesma coisa, só tira o `sudo`:

```bash
!apt-get install -y qtbase5-dev cmake build-essential libomp-dev
```

### macOS

```bash
brew install qt@5 cmake libomp
export CMAKE_PREFIX_PATH="$(brew --prefix qt@5)"
```

## Build

Da raiz do projeto:

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j
```

Isso gera `build/texassolver`. Só precisa rodar uma vez — depois é só
invocar o `solve.py`.

## Uso

### Caso 1 — deixa o `.txt` decidir onde sai o JSON

O arquivo de config tem uma linha `dump_result <arquivo.json>`. Se você
quiser manter isso, rode só:

```bash
python solve.py resources/text/commandline_sample_input.txt
```

O JSON cai no path especificado no `dump_result`, relativo à raiz do
projeto.

### Caso 2 — especifica onde quer o JSON

```bash
python solve.py meu_config.txt saida/resultado.json
```

O `solve.py` reescreve a linha `dump_result` num arquivo temporário antes
de mandar pro solver, então seu `.txt` original não é tocado. O path pode
ser relativo ou absoluto.

### Flags opcionais

```
--mode holdem|shortdeck    Default: holdem
--binary PATH              Default: ./build/texassolver
--resources PATH           Default: ./resources
```

## Exemplo no Colab

```python
# 1. clone / upload do projeto em /content/TexasSolver
!apt-get install -y qtbase5-dev cmake build-essential libomp-dev
!cmake -S /content/TexasSolver -B /content/TexasSolver/build -DCMAKE_BUILD_TYPE=Release
!cmake --build /content/TexasSolver/build -j

# 2. rodar
!python /content/TexasSolver/solve.py \
    /content/TexasSolver/resources/text/commandline_sample_input.txt \
    /content/resultado.json

# 3. carregar o JSON
import json
with open("/content/resultado.json") as f:
    strategy = json.load(f)
```

## Formato do arquivo de configuração

Um comando por linha, no formato `comando valor` (valor separado por
espaço; parâmetros de uma lista separados por vírgula).

### Pote e stack

| Comando | Exemplo | O que faz |
|---|---|---|
| `set_pot` | `set_pot 50` | Pot inicial (dividido 50/50 entre IP e OOP). |
| `set_effective_stack` | `set_effective_stack 200` | Stack efetivo atrás do pot. |
| `set_allin_threshold` | `set_allin_threshold 0.67` | Se uma aposta fica acima desse percentual do stack, vira all-in. |

### Board e ranges

| Comando | Exemplo |
|---|---|
| `set_board` | `set_board Qs,Jh,2h` (3 cartas = flop, 4 = turn, 5 = river) |
| `set_range_ip` | `set_range_ip AA,KK,QQ:0.5,AKs,...` |
| `set_range_oop` | `set_range_oop TT+,AQ+,...` |

Range aceita notação de mão (`AA`, `AKs`, `T9o`) com peso opcional após
`:` (ex.: `QQ:0.5` = 50% do combo).

### Bet sizes por rua e jogador

Formato: `set_bet_sizes <player>,<street>,<action>[,size1[,size2...]]`

- `player`: `ip` ou `oop`
- `street`: `flop`, `turn`, `river`
- `action`: `bet`, `raise`, `donk`, `allin`
- Tamanhos são em percentual do pote.

Exemplo (o do config de amostra):

```
set_bet_sizes oop,flop,bet,50
set_bet_sizes oop,flop,raise,60
set_bet_sizes oop,flop,allin
set_bet_sizes ip,flop,bet,50
set_bet_sizes ip,flop,raise,60
set_bet_sizes ip,flop,allin
set_bet_sizes oop,river,bet,50
set_bet_sizes oop,river,donk,50
set_bet_sizes oop,river,raise,60,100
set_bet_sizes oop,river,allin
```

`allin` não leva tamanho, é booleano (habilita all-in naquela ação).
`donk` só existe para OOP.

### Parâmetros do solver

| Comando | Exemplo | Notas |
|---|---|---|
| `build_tree` | `build_tree` | Constrói a árvore com os parâmetros acima. **Obrigatório** antes de `start_solve`. |
| `set_thread_num` | `set_thread_num 8` | Quantas threads usar. |
| `set_accuracy` | `set_accuracy 0.5` | Exploitability alvo (em % do pote). Menor = mais preciso, mais tempo. |
| `set_max_iteration` | `set_max_iteration 200` | Teto de iterações. Pra testar rápido, 20–50 já dá pra ver se tá convergindo. |
| `set_print_interval` | `set_print_interval 10` | A cada N iterações imprime progresso. |
| `set_use_isomorphism` | `set_use_isomorphism 1` | Otimização de isomorfismo (1 = ligado, recomendado). |
| `start_solve` | `start_solve` | Roda o CFR. |
| `set_dump_rounds` | `set_dump_rounds 2` | Quantas ruas dumpar (1 = só a atual, 2 = atual + próxima, etc.). |
| `dump_result` | `dump_result saida.json` | Escreve o JSON de estratégia. |

### Ordem mínima

```
set_pot ...
set_effective_stack ...
set_board ...
set_range_ip ...
set_range_oop ...
set_bet_sizes ...        (quantos precisar)
set_allin_threshold ...
build_tree
set_thread_num ...
set_accuracy ...
set_max_iteration ...
set_print_interval ...
set_use_isomorphism 1
start_solve
set_dump_rounds 2
dump_result saida.json
```

Veja `resources/text/commandline_sample_input.txt` como ponto de partida.

## Formato do JSON de saída

Estrutura recursiva de nós da árvore. Chaves principais:

- `actions` — lista de ações disponíveis no nó (ex.: `"CHECK"`, `"BET 50"`).
- `strategy` — dicionário `mão → [prob_ação_0, prob_ação_1, ...]`.
  Probabilidades somam 1 por mão.
- `childrens` — objeto com as subárvores por ação.
- `node_type` — `"Action Node"`, `"Chance Node"`, `"Showdown Node"`, `"Terminal Node"`.

Para consumir em Python:

```python
import json
with open("resultado.json") as f:
    tree = json.load(f)

# estratégia da raiz
root_actions = tree["actions"]
root_strategy = tree["strategy"]
for hand, probs in list(root_strategy.items())[:5]:
    print(hand, dict(zip(root_actions, probs)))
```

## Dicas de performance

- Flop completo (3 ruas) com muitos bet sizes é caro. Comece com 1–2 sizes
  por rua e `max_iteration` baixo pra medir.
- `set_use_isomorphism 1` reduz bastante o tempo de turn/river.
- Threads: ajuste pro número de cores físicos (no Colab free, costuma
  ser 2).

## Troubleshooting

**`Binary not found at build/texassolver`**
Rodou `cmake --build build`? Confira que gerou o executável.

**`Could NOT find Qt5`**
Faltou `qtbase5-dev`. No Colab: `!apt-get install -y qtbase5-dev`.

**`Solver finished but <path> was not produced`**
Provavelmente o `dump_result` apontou pra diretório que não existe. Se
você usou a forma de 2 argumentos do `solve.py`, a pasta é criada
automaticamente; se deixou o config decidir, garanta que o path é
relativo à raiz do projeto e que a pasta existe.
