# Issue 06: Painel Informativo Metodológico Contextual

**Status:** `ready-for-agent`  
**Tipo:** AFK  
**Parent:** [.scratch/arbo-view/PRD.md](../PRD.md)

## What to build

Implementar o componente de interface do painel lateral direito (`Região 3 — Informações Metodológicas`). Sempre que o usuário clicar em um item de camada na árvore esquerda ou ativar uma camada, o painel direito deve preencher instantaneamente um card científico estruturado contendo: (A) Identificação da Camada e tipo de dado; (B) Objetivo da análise; (C) Procedência (satélite, resolução de 2m, data, CRS SIRGAS 2000 UTM); (D) Método e parâmetros (ex: fórmula espectral do MSAVI, mitigação de ruído de solo urbano de asfalto/concreto); e (E) Interpretação cartográfica das cores e grandezas.

## Acceptance criteria

- [ ] Painel lateral direito exibe estado vazio inicial com orientações claras para o usuário selecionar uma camada.
- [ ] Seleção de qualquer camada do catálogo renderiza imediatamente seus metadados científicos nas 5 seções estruturadas (Identificação, Objetivo, Procedência, Método, Interpretação).
- [ ] O texto metodológico do MSAVI explicita o papel da fórmula de Qi et al. (1994) na mitigação do background de solo urbano e na preservação da coerência com a monografia.
- [ ] Botão de recolher/expandir o painel direito funciona suavemente, disparando `map.invalidateSize()`.
- [ ] Testes de renderização do painel verificando injeção correta de texto a partir do catálogo.

## Blocked by

- [.scratch/arbo-view/issues/04-vector-geojson-rendering-symbology.md](04-vector-geojson-rendering-symbology.md)
