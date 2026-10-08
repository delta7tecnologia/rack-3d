# Esquema do config.json

Exemplo completo: `assets/exemplos/intelbras-12u.json`. Todas as medidas em milímetros. U = 44,45 mm.

```json
{
  "cliente": "Nome do cliente",
  "rack": {
    "nome": "Rack 12U",
    "local": "Sala técnica",
    "marca": "Intelbras",
    "modelo": "",
    "u": 12,
    "largura": 550, "altura": 599.5, "profundidade": 472,
    "porta": true
  },
  "unidades": [ ... ],
  "traseira": [ ... ],
  "cabos": [ ... ]
}
```

## rack

| Campo | Obrigatório | Observação |
|---|---|---|
| `u` | sim | Altura útil em U. |
| `largura`, `altura`, `profundidade` | sim | Dimensões **externas** (L × A × P). `altura` precisa ser maior que `u × 44,45`; a diferença vira as tampas de topo e base. |
| `nome` | não | Título da página. Padrão: `Rack {u}U`. |
| `local`, `marca`, `modelo` | não | Aparecem no cabeçalho e no PDF. |
| `porta` | não | `false` remove a porta de vidro. |

Se o usuário não souber as medidas, estime e **avise**: largura 550, altura `u × 44,45 + 66`, profundidade 450.

## unidades (frente)

Cada item ocupa `u` (U inicial, de cima para baixo) e `h` U de altura. Não cadastre espaços livres, eles são detectados sozinhos.

| `tipo` | Altura padrão | Opções |
|---|---|---|
| `patch_panel` | 1U (24 portas), 2U (48) | `portas` |
| `cover` | 1U | `h` |
| `organizador` | 1U | `h` |
| `switch` | 1U | `portas` (24 padrão, 48 ok), `sfp` (2 padrão) |
| `balun` | 1U | `portas` (painel de baluns de câmeras) |
| `roteador` | 1U | `portas` (8 padrão), `sfp` |
| `nobreak` | 2U | `h` |
| `servidor` | 1U | `h` |
| `bandeja` | 1U | `itens` (lista de equipamentos sobre a bandeja) |
| `generico` | 1U | `h`, `cor` (hex) |

Todos aceitam `nome` e `descricao` (sem eles, o nome é o do tipo e a descrição é gerada).

### Itens da bandeja

Ficam lado a lado, da esquerda para a direita, com 12 mm entre eles. A largura útil da bandeja é 436 mm; o validador recusa se a soma passar disso.

| `tipo` | L × A × P padrão (mm) |
|---|---|
| `hex` (MikroTik hEX) | 113 × 28 × 89 |
| `onu` | 150 × 32 × 105 |
| `roteador_wifi` | 140 × 38 × 100 |
| `dvr` | 270 × 42 × 240 |
| `controladora_led` | 144 × 40 × 120 |
| `dispositivo` (qualquer outro) | 150 × 40 × 120 |

Sobrescreva com `w`, `h`, `d` e, em `dispositivo`, `cor`. Item com mais de 41 mm de altura passa de 1U: o validador avisa se o U acima estiver ocupado.

## traseira

```json
{"u": 5, "tipo": "regua", "nome": "Régua de tomadas AC 220 V", "tomadas": 5}
```

`tipo`: `regua` (1U, `tomadas` padrão 5) ou `generico`. A posição `u` usa a mesma numeração da frente, de cima para baixo.

## cabos

```json
{"de": 1, "para": 4, "qtd": 12, "cor": "#1f6fe5"}
```

`de` e `para` são o `u` inicial de dois equipamentos da frente com portas (`patch_panel`, `switch`, `balun`, `roteador`). Liga a porta 1 à porta 1, a 2 à 2, etc. `qtd` padrão 12; `cor` padrão azul. Desenhar todas as portas deixa a imagem carregada, então 12 é um bom padrão para apresentação.

## O que o validador recusa e avisa

Recusa (erro): campo faltando, tipo desconhecido, equipamento fora do rack, U usado duas vezes, altura externa menor ou igual à útil, itens que não cabem na bandeja, cabo ligando equipamento sem portas. Avisa: largura externa abaixo de 500 mm (19 pol. não cabe), profundidade abaixo de 300 mm, item da bandeja mais alto que 1U com o U de cima ocupado, patch panel ou switch com mais de 48 portas.
