# WebExtract Studio 1.0.0 · Português

[English](../../README.md) · [LICENSE](../../LICENSE) · [AI](../../ai_plugins/README.md)

## Extração de páginas autorizadas

Selecione linhas de tabelas ou listas HTML estáticas na interface em persa. Confira os campos e exporte para Excel, CSV ou JSONL. O SQLite registra cada página e evita duplicatas. O agendamento funciona apenas com o aplicativo aberto.

## Instalação e teste

**1.** Baixe o código de um repositório confiável e descompacte-o. Na raiz do projeto, crie um ambiente virtual com Python 3.11.

```sh
python -m venv .venv
```

**2.** Linux / macOS: `source .venv/bin/activate` · Windows PowerShell: `.\.venv\Scripts\Activate.ps1`

Ative o ambiente e instale as versões fixadas das dependências e o navegador. O primeiro download exige internet. Escolha uma pasta que ainda não exista.

```sh
python -m pip install -r requirements.lock
python -m pip install --no-build-isolation --no-deps -e .
python -m playwright install chromium
python -m webextract demo --out runs/sample
```

**3.** O exemplo local gera três registros únicos. O primeiro comando abre a interface. O segundo só deve ser usado para retomar uma execução interrompida com o mesmo projeto e a mesma pasta.

```sh
python -m webextract.gui
python -m webextract run project.json --out runs/job --resume
```

Respeite permissões e regras de robots. Os backups não são criptografados. O envio a modelos externos exige autorização explícita. A validação no Windows está pendente.

> [!WARNING]
> ⚠️ **Isenção de responsabilidade e uso comercial:**
> Este projeto pessoal independente destina-se exclusivamente ao ensino e à pesquisa científica e acadêmica. Qualquer exploração comercial, reprodução industrial ou uso em sistemas com fins lucrativos exige autorização prévia, expressa e por escrito do editor original e do proprietário das fontes. O autor não se responsabiliza por usos fora da pesquisa ou por comercialização não autorizada.
>
> ⚠️ **Disclaimer & Commercial Use Notice:**
> This project is an independent personal initiative developed strictly for academic, research, and educational purposes. Any commercial exploitation, industrial reproduction, or monetization strictly requires prior written permission from the original publisher and source owner. The author assumes no liability for unauthorized or non-research commercial deployment.
