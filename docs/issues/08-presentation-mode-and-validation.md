# Issue 08: Modo de Apresentação Acadêmica, Validação Integrada e Documentação

**Status:** `ready-for-agent`  
**Tipo:** HITL  
**Parent:** [.scratch/arbo-view/PRD.md](../PRD.md)

## What to build

Implementar o Modo de Apresentação Acadêmica acionado pelo botão "Apresentar" no cabeçalho superior. Ao ser ativado, os painéis laterais esquerdo e direito são recolhidos com animação fluida, o mapa se expande para 100% da área útil do navegador, o cabeçalho se torna compacto e uma legenda flutuante semi-transparente minimalista permanece acessível. Elaborar o script de exportação/preparação de dados `scripts/export_data_to_web.py` para converter amostras reais dos 4 bairros de `03_Dados_e_Bases/` e `Outputs/` para o formato da web. Validar a aplicação ponta a ponta e produzir o `README.md` com guia passo a passo de reprodução local.

## Acceptance criteria

- [ ] Botão "Apresentar" ativa modo de tela limpa recolhendo painéis laterais e redimensionando o mapa perfeitamente.
- [ ] Legenda flutuante compacta permanece legível sobre o mapa no canto inferior direito durante a apresentação.
- [ ] Tecla de atalho `Esc` ou botão "Sair da Apresentação" restaura os painéis laterais instantaneamente.
- [ ] Script `scripts/export_data_to_web.py` documentado e testado para conversão de GPKG e TIF em GeoJSON e tiles.
- [ ] Validação visual e espacial nos 4 bairros (Litorâneo, São Silvano, Shell e Ilha do Frade) confirmando alinhamento dos dados com os mapas da monografia.
- [ ] `README.md` completo detalhando requisitos, comando de execução local (`python3 -m http.server 8000`) e catálogo de dados.
- [ ] Revisão visual e aprovação com o pesquisador/autor (HITL).

## Blocked by

- [.scratch/arbo-view/issues/07-dynamic-legends-and-attribute-inspection.md](07-dynamic-legends-and-attribute-inspection.md)
