# Issue 01: Scaffold e Servidor Estático Local com Grid de 6 Regiões

**Status:** `completed`  
**Tipo:** AFK  
**Parent:** [.scratch/arbo-view/PRD.md](../PRD.md)

## What to build

Construir a estrutura fundamental da aplicação web estática `arbo-view`. Criar o esqueleto HTML5 semântico organizado nas 6 regiões da especificação (`CABEÇALHO`, `CAMADAS`, `INFORMAÇÕES`, `MAPA`, `LEGENDA`, `BARRA INFERIOR`), com folhas de estilo CSS responsivas para tela de referência 1440×900px, paleta visual acadêmica (azul-marinho `#1a365d`, neutros claros `#f7fafc`, cinzas para bordas), ícones SVG essenciais e script de inicialização do servidor HTTP estático local (`src/scripts/serve.py`).

## Acceptance criteria

- [x] Estrutura completa de diretórios criada sob `04_Codigo_e_Processamento/01_Scripts/arbo-view/` (`public/`, `src/`, `tests/`, `docs/`).
- [x] Arquivo `public/index.html` estruturado nas 6 regiões espaciais com cabeçalho, containers de painéis laterais, viewport do mapa central e barra inferior.
- [x] Layout CSS flexbox/grid implementado com suporte à tela de referência 1440×900 e colapso responsivo de painéis (`public/css/styles.css` e `presentation.css`).
- [x] Execução local via `src/scripts/serve.py` carrega a página no navegador servindo a pasta `public/` sem erros 404.
- [x] Teste unitário/smoke verificando a existência dos seletores essenciais do DOM no `index.html` aprovado (4/4 testes verdes via `uv run pytest`).

## Blocked by

None - can start immediately

