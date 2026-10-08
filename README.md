# rack-3d-ctech

Skill do Claude que gera o esboço 3D interativo de um rack de TI para apresentar a clientes da CTech, com logo da CTech, vistas de frente, fundo, 3/4, lateral e topo, equipamentos posicionados por U, régua de tomadas, cabos de rede e um PDF com as vistas.

| Documento | Para quê |
|---|---|
| [docs/INSTALACAO.md](docs/INSTALACAO.md) | Instalar a skill (Claude Desktop/claude.ai e Claude Code) e as dependências do PDF |
| [docs/MANUAL-DE-USO.md](docs/MANUAL-DE-USO.md) | Como pedir um projeto, o briefing, ajustes, PDF e solução de problemas |
| [rack-3d-ctech/references/config.md](rack-3d-ctech/references/config.md) | Esquema do `config.json` (equipamentos, medidas, cabos) |

## Instalação rápida

```bash
git clone https://github.com/claudersonpereira/rack-3d-ctech.git
cd rack-3d-ctech
mkdir -p ~/.claude/skills && cp -R rack-3d-ctech ~/.claude/skills/
```

No Claude Desktop ou claude.ai, envie [dist/rack-3d-ctech.skill](dist/rack-3d-ctech.skill) em Configurações → Capacidades → Skills. Detalhes em [docs/INSTALACAO.md](docs/INSTALACAO.md).

## Uso em uma linha

Diga ao Claude: "monta o projeto de rack do cliente X" (ou envie o desenho/foto do rack). Ele faz o briefing em múltipla escolha e devolve a página 3D e o PDF.

## Estrutura

```
rack-3d-ctech/          a skill (copie esta pasta)
  SKILL.md
  references/           briefing.md, config.md
  scripts/              build_rack.py, export_pdf.py
  assets/               template.html, logos, three.js, exemplo
dist/rack-3d-ctech.skill   a mesma skill empacotada para upload
docs/                   manuais
```
