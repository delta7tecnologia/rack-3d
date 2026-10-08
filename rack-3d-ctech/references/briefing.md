# Briefing do projeto de rack

Objetivo: sair daqui com tudo que o `config.json` precisa, sem cansar o usuário. Pergunte pouco, em rodadas, e sempre proponha um padrão que ele só precise aprovar.

## Antes de perguntar

Releia a conversa e os anexos. Se o usuário já mandou imagem da frente e do fundo do rack, extraia: quantos U, o que fica em cada U, régua de tomadas atrás. Se mandou foto ou link do modelo do rack, extraia marca e medidas. Depois confirme em uma frase ("Li o desenho: 12U, patch panel no U1... certo?") e pergunte só o que ficou em aberto.

## Rodada 0: texto livre (uma mensagem no chat)

Esses três campos não têm opções razoáveis, então não force múltipla escolha:

> Me passa: nome do cliente, nome do rack e local de instalação (ex.: "Cliente X, Rack Principal, sala técnica do 2º andar").

Pule o que já foi informado.

## Rodada 1: o rack (`AskUserQuestion`, 4 perguntas)

1. **Tamanho** (header `Tamanho`): `6U`, `9U`, `12U`, `22U`. Outros tamanhos (16U, 24U, 42U) o usuário digita em "Outro".
2. **Dimensões externas L × A × P** (header `Medidas`):
   - `Intelbras 12U: 550 × 599,5 × 472 mm` (só ofereça se o tamanho for 12U)
   - `Estimar pelo tamanho (aviso no projeto)`
   - `Tenho as medidas` (o usuário digita em "Outro")
3. **Marca do rack** (header `Marca`): `Intelbras`, `Sem marca definida`. Outras marcas em "Outro".
4. **Porta** (header `Porta`): `Com porta de vidro`, `Sem porta`.

## Rodada 2: equipamentos da frente (`AskUserQuestion`, 4 perguntas, todas `multiSelect`)

O limite é 4 opções por pergunta, então divida por grupo. Em todas, "Outro" cobre o que não está listado.

1. **Passivos** (header `Passivos`): `Patch panel`, `Cover plate`, `Organizador de cabos`, `Bandeja`.
2. **Ativos** (header `Ativos`): `Switch`, `Roteador de borda`, `Painel de balun (câmeras)`, `Servidor`.
3. **Energia** (header `Energia`): `Nobreak`, `Régua de tomadas (parte de trás)`, `Nenhum dos dois`.
4. **Sobre bandejas** (header `Bandejas`): `Roteador/ONU do provedor`, `DVR de câmeras`, `Controladora de painel de LED`, `MikroTik hEX`.

Quantidades e modelos ("2 switches, um deles MikroTik") o usuário informa em "Outro" ou na confirmação do layout.

## Rodada 3: layout proposto

Monte uma proposta de cima para baixo com os itens escolhidos e mostre em uma lista curta:

```
U1  Patch panel (24 portas)
U2  Cover plate
U3  Organizador
U4  Switch
...
U10 Bandeja (roteador, ONU)
U12 Nobreak
```

Critérios: leve e passivo em cima; organizador entre patch panel e switch; cover plate para fechar vão visível; nobreak e servidor embaixo por causa do peso; bandejas na metade de baixo com 1U livre acima quando o equipamento for mais alto que 1U. Se os itens não couberem nos U informados, avise e proponha o que cortar ou um rack maior. Depois pergunte (`AskUserQuestion`):

- **Layout** (header `Layout`): `Aceitar este layout`, `Inverter a ordem`, `Vou ajustar` ("Outro": o usuário descreve U a U).
- **Parte de trás** (header `Traseira`): `Sem réguas`, `1 régua de tomadas`, `2 réguas de tomadas`, `3 ou mais` ("Outro" para posição, ex.: "U5 e U8").
- **Cabos** (header `Cabos`): `12 cabos patch panel → switch`, `Todas as portas`, `Sem cabos`.
- **PDF** (header `PDF`): `Gerar PDF também`, `Só a página 3D`.

Se não houver patch panel ou switch no rack, pule a pergunta de cabos.

## Depois do briefing

Escreva o config (ver `config.md`), rode `build_rack.py` e siga o fluxo do SKILL.md. Se o validador reclamar de algo que o usuário decidiu (por exemplo, itens da bandeja largos demais), explique o problema e ofereça a correção mais simples em vez de adivinhar.
