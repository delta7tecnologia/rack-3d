---
name: rack-3d-ctech
description: Cria a apresentação 3D interativa de um rack de TI (esboço de montagem) para clientes da CTech, com a logo da CTech, vistas de frente, fundo, 3/4, lateral e topo, equipamentos posicionados por U, régua de tomadas na parte de trás, cabos de rede e um PDF com as vistas. Começa com um briefing de múltipla escolha (cliente, nome e local do rack, tamanho em U, dimensões, equipamentos por U). Use sempre que o usuário falar em projeto de rack, montagem de rack, layout ou elevação do rack, esboço 3D de rack, apresentação de rack para cliente, organizar equipamentos por U, ou mandar desenho/foto de rack para virar projeto, mesmo sem citar a palavra skill.
---

# Rack 3D CTech

Gera a mesma apresentação que a CTech usa com clientes: uma página 3D interativa (publicada como artifact) e um PDF com as vistas estáticas. O visual, a logo e o comportamento vêm do template em `assets/`; o que muda de cliente para cliente é só o `config.json`. Por isso o trabalho é levantar os dados certos, montar o config e rodar os scripts. Não reescreva o template a cada cliente.

## Fluxo

1. **Briefing.** Siga `references/briefing.md`. Resumo: aproveite tudo que o usuário já disse ou mandou (texto, desenho de frente e de fundo, foto do rack) e pergunte só o que falta. Nome do cliente, nome do rack e local são texto livre: peça os três numa mensagem curta. O resto vai em múltipla escolha com `AskUserQuestion`, em rodadas de até 4 perguntas.
2. **Config.** Monte o `config.json` conforme `references/config.md` (campos, tipos de equipamento, medidas padrão). Salve no diretório de trabalho, não dentro da skill.
3. **Gerar e validar.**
   ```bash
   python scripts/build_rack.py config.json -o rack.html
   ```
   O script recusa o que é fisicamente impossível (equipamento fora do rack, U usado duas vezes, itens da bandeja que não cabem na largura, altura externa menor que a útil) e avisa sobre o que é suspeito. Corrija o config e rode de novo. Ele imprime o título da página, use-o como título do artifact.
4. **Publicar.** Publique `rack.html` como artifact com a ferramenta Artifact (ícone `server`, título impresso pelo script, descrição de uma frase). Sem Artifact disponível, envie o HTML com `SendUserFile`. Em ajustes posteriores, edite o config, gere de novo e republique o mesmo arquivo para manter o link e o título.
5. **PDF.**
   ```bash
   python scripts/export_pdf.py config.json -o rack.pdf
   ```
   Renderiza as quatro vistas num Chromium headless (Playwright, já instalado no ambiente) e monta um PDF A4 paisagem: resumo com tabela por U e duas páginas de vistas. Envie com `SendUserFile`.
6. **Fechar.** Duas ou três frases: o que foi entregue, as premissas que você assumiu (veja abaixo) e o que o usuário pode pedir para ajustar.

## O que dizer ao usuário sobre as premissas

O modelo é um esboço para apresentação, não um desenho técnico. Diga sempre, de forma curta, o que não veio do briefing e foi estimado: profundidade dos equipamentos, medidas dos itens sobre bandejas, quantos cabos foram desenhados, ordem dos itens dentro da bandeja. Se o usuário não informou as dimensões externas do rack, use a estimativa de `references/config.md` e avise, porque medida errada num projeto de cliente é pior que medida ausente.

## Regras que importam

- **Logo fixa da CTech.** Está embutida no template (variantes para tema claro e escuro). Não troque nem peça logo do cliente.
- **Não invente modelos.** Se o usuário disse "switch", é "Switch" com o nome que ele deu. Use nomes e marcas exatamente como ele escreveu, só corrigindo ortografia óbvia (ex.: "ballons" vira "balun").
- **Espaço livre aparece sozinho.** Não cadastre U livres no config; o template detecta as lacunas e rotula como "Livre".
- **Peso embaixo.** Ao propor um layout, nobreak e servidores vão na parte de baixo, patch panel e organizadores no topo. Mostre a proposta e deixe o usuário ajustar.
- **Item fora do catálogo.** Use `generico` (rack) ou `dispositivo` (bandeja), com nome e altura em U. Melhor um bloco com o nome certo do que forçar um tipo errado.
- **Edições pequenas** (trocar um nome, mover um equipamento, mudar quantidade de cabos) são mudanças no config seguidas de novo build. Só mexa em `assets/template.html` para mudar o visual de todos os clientes de uma vez.

## Arquivos

- `references/briefing.md`: perguntas do briefing, opções de cada rodada e como propor o layout.
- `references/config.md`: esquema do config.json, catálogo de equipamentos e medidas padrão.
- `assets/template.html`: página 3D (three.js r128). `assets/exemplos/intelbras-12u.json`: config completo de referência, o rack que originou a skill.
- `assets/vendor/three.r128.min.js`: usado só para renderizar o PDF offline.
- `scripts/build_rack.py`, `scripts/export_pdf.py`.
