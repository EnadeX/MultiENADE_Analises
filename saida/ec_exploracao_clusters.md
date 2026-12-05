# EC — Exploração do agrupamento

Reconstrução da fase exploratória (ver `_exploracao.py`): não é o script original.

Base: 161 cursos.

| Entradas do K-Means | Entradas | Silhouette | Cursos por grupo | NT_GER média por grupo | Diferença máx. − mín. | Registro |
|---|---|---|---|---|---|---|
| Infraestrutura + cotas, COM a nota | 13 | 0,133 | 79/47/35 | 39,16 / 35,84 / 35,27 | 3,890 | 0,133; 39,14 / 35,84 / 35,22 |
| Infraestrutura + cotas, sem a nota | 12 | 0,142 | 71/48/42 | 38,38 / 36,80 / 36,23 | 2,150 | 0,142; 38,36 / 36,79 / 36,19 (dif, 2,2) |
| + renda | 13 | 0,136 | 65/57/39 | 38,11 / 37,22 / 36,24 | 1,870 | 0,136; diferença quase igual |
| + bolsa/financiamento (escolhido) | 23 | 0,211 | 73/16/72 | 39,83 / 37,57 / 34,77 | 5,057 | 0,211; 73/16/72; 39,80 / 37,57 / 34,75 (dif, 5,0) |
| + renda + bolsa | 24 | 0,201 | 74/8/79 | 39,71 / 35,91 / 35,27 | 4,439 | 0,201; um grupo com 8 cursos |
| + bolsa/financiamento, n_init = 50 (correção da verificação) | 23 | 0,212 | 74/8/79 | 39,71 / 35,91 / 35,27 | 4,439 | artigo: 74/79/8 |
