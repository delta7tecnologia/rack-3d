# Manual de instalação

A skill é a pasta `rack-3d-ctech/`. Há três formas de instalar; use a que corresponde ao seu Claude.

## Requisitos

| Item | Para quê | Obrigatório |
|---|---|---|
| Python 3.9+ | `build_rack.py` (gera a página 3D). Usa só a biblioteca padrão | Só no Claude Code. No Claude Desktop/claude.ai o ambiente da skill já traz |
| `reportlab` e `playwright` + Chromium | `export_pdf.py` (gera o PDF) | Só se for gerar PDF localmente |
| Conexão com a internet | A página publicada carrega o three.js por CDN | Para abrir a página 3D |

## Opção 1: Claude Desktop ou claude.ai

1. Baixe [`dist/rack-3d-ctech.skill`](../dist/rack-3d-ctech.skill) (botão *Download raw file* no GitHub).
2. Abra **Configurações → Capacidades → Skills** (o caminho pode variar um pouco conforme a versão).
3. Clique em **Enviar skill** e selecione o arquivo `.skill`.
4. Ative a skill `rack-3d-ctech` na lista.

Teste: em uma conversa nova, escreva "quero montar o projeto de um rack para um cliente". O Claude deve iniciar o briefing da CTech.

## Opção 2: Claude Code (terminal ou app desktop, aba Code)

Instalação para todos os seus projetos:

```bash
git clone https://github.com/claudersonpereira/rack-3d-ctech.git
mkdir -p ~/.claude/skills
cp -R rack-3d-ctech/rack-3d-ctech ~/.claude/skills/
```

Instalação só em um projeto (a skill vai junto com o repositório dele):

```bash
mkdir -p .claude/skills
cp -R rack-3d-ctech/rack-3d-ctech .claude/skills/
```

Reinicie a sessão do Claude Code. Confirme digitando `/` e procurando `rack-3d-ctech`, ou peça "monta o rack do cliente X".

Para atualizar depois: `git pull` no clone e copie a pasta de novo por cima.

## Opção 3: pelo arquivo .skill via terminal

O `.skill` é um zip da pasta:

```bash
unzip dist/rack-3d-ctech.skill -d ~/.claude/skills/
```

## Dependências do PDF

A página 3D não precisa de nada além do Python. Para o PDF:

```bash
pip install reportlab playwright
playwright install chromium
```

No Claude Desktop/claude.ai o Playwright já vem no ambiente e esta etapa não é necessária.

Teste local, sem o Claude:

```bash
cd ~/.claude/skills/rack-3d-ctech
python3 scripts/build_rack.py assets/exemplos/intelbras-12u.json -o /tmp/rack.html
python3 scripts/export_pdf.py assets/exemplos/intelbras-12u.json -o /tmp/rack.pdf
open /tmp/rack.html /tmp/rack.pdf     # no Linux: xdg-open
```

Se o primeiro comando imprimir `ok: ... título 'Cliente Exemplo Rack 12U'`, a skill está funcionando.

## Desinstalar

```bash
rm -rf ~/.claude/skills/rack-3d-ctech
```

No Claude Desktop/claude.ai, remova pela mesma tela de Skills.

## Problemas comuns

| Sintoma | Causa e solução |
|---|---|
| A skill não aparece | Pasta no lugar errado. O caminho correto é `~/.claude/skills/rack-3d-ctech/SKILL.md`, sem pasta extra no meio. Reinicie a sessão |
| `ModuleNotFoundError: reportlab` | Rode `pip install reportlab playwright` |
| `Executable doesn't exist` (Playwright) | Rode `playwright install chromium` |
| Página 3D em branco offline | A página publicada usa o three.js por CDN. Abra com internet, ou gere com `--offline` |
