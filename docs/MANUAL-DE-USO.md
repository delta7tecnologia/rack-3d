# Manual de uso: skill rack-3d-ctech

Gera o esboço de montagem de um rack de TI para apresentar ao cliente: uma página 3D interativa e um PDF com as vistas. O visual e a logo da CTech já vêm prontos; o que muda de um cliente para outro é só o `config.json`, que o Claude monta a partir do briefing.

> É um esboço para apresentação, não um desenho técnico. Medidas e profundidades estimadas são avisadas no final.

## 1. Como iniciar

Basta pedir em linguagem natural. Exemplos que ativam a skill:

- "Monta o projeto de rack do cliente Padaria Sol, rack de 12U."
- "Quero um esboço 3D do rack da sala técnica."
- "Segue o desenho da frente e do fundo do rack, transforma em projeto." (anexe imagem ou foto)
- "Organiza esses equipamentos por U e me mostra em 3D."

Se você já mandar texto, desenho ou foto, o Claude aproveita e pergunta só o que faltar.

## 2. O briefing

### Rodada 0: texto livre

Uma mensagem com três dados:

> Cliente Padaria Sol, Rack Principal, sala técnica do 2º andar

### Rodada 1: o rack (múltipla escolha)

| Pergunta | Opções |
|---|---|
| Tamanho | 6U, 9U, 12U, 22U (outros em "Outro": 16U, 24U, 42U) |
| Medidas externas L × A × P | Intelbras 12U (550 × 599,5 × 472 mm), estimar pelo tamanho, ou digitar as medidas |
| Marca | Intelbras, sem marca, ou outra |
| Porta | Com porta de vidro, sem porta |

Se escolher estimar, o projeto leva um aviso de medida estimada. Informe a medida real sempre que tiver, porque medida errada em projeto de cliente é pior que medida ausente.

### Rodada 2: equipamentos da frente (múltipla escolha, pode marcar vários)

| Grupo | Opções |
|---|---|
| Passivos | Patch panel, cover plate, organizador de cabos, bandeja |
| Ativos | Switch, roteador de borda, painel de balun (câmeras), servidor |
| Energia | Nobreak, régua de tomadas (parte de trás), nenhum |
| Sobre bandejas | Roteador/ONU do provedor, DVR, controladora de painel de LED, MikroTik hEX |

Quantidades e modelos ("2 switches, um deles MikroTik") entram em "Outro". Use os nomes exatamente como quer que apareçam; o Claude só corrige ortografia óbvia.

### Rodada 3: layout proposto

O Claude monta uma lista de cima para baixo:

```
U1  Patch panel (24 portas)
U2  Cover plate
U3  Organizador
U4  Switch
...
U10 Bandeja (roteador, ONU)
U12 Nobreak
```

Critério: leve e passivo em cima, nobreak e servidor embaixo (peso), bandejas na metade de baixo. Você escolhe aceitar, inverter a ordem ou ajustar U a U. Depois define:

| Pergunta | Opções |
|---|---|
| Parte de trás | Sem réguas, 1, 2, 3 ou mais réguas (ou posição, ex.: "U5 e U8") |
| Cabos | 12 cabos patch panel → switch, todas as portas, sem cabos |
| PDF | Gerar PDF também, ou só a página 3D |

Se os itens não couberem nos U informados, o Claude avisa e propõe o que cortar ou um rack maior.

## 3. O que você recebe

1. **Página 3D interativa** publicada como artifact, com título "Cliente Rack". Gire, aproxime e alterne entre as vistas: frente, fundo, 3/4, lateral e topo. Tem tema claro e escuro, e a logo da CTech troca junto.
2. **PDF A4 paisagem** (se pedido): página de resumo com a tabela de equipamentos por U e duas páginas com as quatro vistas.
3. **Fechamento** com as premissas estimadas: profundidade dos equipamentos, medidas dos itens sobre bandejas, quantidade de cabos desenhados e ordem dentro das bandejas.

Espaço livre aparece sozinho, rotulado "Livre". Não precisa informar.

## 4. Pedindo ajustes

Peça em português normal; o Claude altera o config e republica **no mesmo link**:

- "Troca o switch do U4 por um de 48 portas."
- "Move o nobreak para o U10."
- "Adiciona uma régua de tomadas no U8, na parte de trás."
- "Tira os cabos."
- "Coloca um DVR na bandeja do U9."
- "Muda o nome do cliente para Padaria Sol Ltda."

Item que não está no catálogo vira um bloco genérico com o nome e a altura em U que você informar.

## 5. Catálogo de equipamentos

| Tipo | Altura padrão | Observações |
|---|---|---|
| Patch panel | 1U (24 portas), 2U (48) | |
| Cover plate | 1U | fecha vão visível |
| Organizador | 1U | |
| Switch | 1U | 24 portas + 2 SFP por padrão, 48 ok |
| Balun (câmeras) | 1U | painel de baluns |
| Roteador | 1U | 8 portas por padrão |
| Nobreak | 2U | |
| Servidor | 1U | altura configurável |
| Bandeja | 1U | recebe itens lado a lado: hEX, ONU, roteador Wi-Fi, DVR, controladora de LED, outros |
| Genérico | 1U | nome, altura e cor livres |
| Régua de tomadas (traseira) | 1U | 5 tomadas por padrão |

Esquema completo e medidas dos itens de bandeja: [config.md](../rack-3d-ctech/references/config.md).

## 6. Regras e limites

O gerador **recusa** o que é fisicamente impossível: equipamento fora do rack, mesmo U usado duas vezes, itens da bandeja mais largos que 436 mm somados, altura externa menor que a útil, cabo ligando equipamento sem portas. Ele **avisa** sobre largura externa abaixo de 500 mm (19 pol. não cabe), profundidade abaixo de 300 mm, item de bandeja mais alto que 1U com o U de cima ocupado, e patch panel ou switch com mais de 48 portas.

Outras regras fixas:

- A logo é sempre a da CTech; não é trocada pela do cliente.
- O Claude não inventa modelos nem marcas.
- Mudar o visual para todos os clientes é editar `assets/template.html`; para um cliente, só o config.

## 7. Uso avançado: sem o Claude

Quem quiser rodar direto pode editar um `config.json` (parta de `assets/exemplos/intelbras-12u.json`) e usar:

```bash
python3 scripts/build_rack.py config.json -o rack.html
python3 scripts/export_pdf.py config.json -o rack.pdf
```

O PDF exige `reportlab` e `playwright` (ver [INSTALACAO.md](INSTALACAO.md)).

## 8. Solução de problemas

| Sintoma | O que fazer |
|---|---|
| A skill não dispara | Cite "projeto de rack" ou "esboço 3D de rack" no pedido, ou confira a instalação |
| Erro de "U usado duas vezes" | Dois equipamentos se sobrepõem. Lembre que nobreak ocupa 2U |
| Erro de bandeja | A soma das larguras passou de 436 mm. Remova um item ou use uma segunda bandeja |
| Imagem do PDF vazia | Instale o Chromium do Playwright (`playwright install chromium`) |
| Quero outro padrão de cabos | Peça "todas as portas" ou outro número; 12 é o padrão por clareza visual |
