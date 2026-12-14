# Analisador de Telemetria de Sensores (Python)

> **Disclaimer:** projeto independente de estudo, criado para portfólio. Não é afiliado, patrocinado ou endossado pela Bosch.

## Problema
Equipamentos industriais geram séries de leituras de sensores. Antes de
qualquer dashboard, é preciso validar os dados, resumir o comportamento e
apontar leituras anômalas que merecem investigação (manutenção preditiva).

## O que demonstra
- Leitura e validação de CSV com a biblioteca padrão (sem dependências)
- Estatísticas descritivas por grandeza (média, min, max, desvio-padrão)
- Detecção de anomalias por limite físico e por z-score
- CLI com `argparse`, saída legível ou JSON, códigos de saída corretos
- Testes automatizados com `unittest` e dados de exemplo determinísticos

## Como rodar
```bash
python3 generate_sample.py                 # gera data/sample_telemetry.csv
python3 telemetry.py data/sample_telemetry.csv
python3 telemetry.py data/sample_telemetry.csv --json --z-threshold 2.0
```

## Como testar
```bash
python3 -m unittest discover -s tests -v
```

## Próximos passos
- Suporte a múltiplos sensores com estatísticas agrupadas por `sensor_id`
- Janela móvel para detectar deriva (drift) ao longo do tempo
- Exportar anomalias para CSV e plotar séries com matplotlib
