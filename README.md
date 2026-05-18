# Gerador de Placas Veiculares

Este programa gera imagens de placas veiculares brasileiras usando modelos de placa antigos e Mercosul.

## Como usar

1. Execute o programa:
   ```bash
   python main.py
   ```

2. Responda às perguntas:
   - Tipo de placa: `antigo` ou `mercosul`
   - Ação: `inserir` ou `gerar`
   - Se escolher `gerar`, informe a quantidade de placas a criar
   - Se escolher `inserir`, digite uma placa no formato correto

## Resultado

- As placas geradas são salvas em `imagens_placas/`
- O histórico é registrado em `placas.txt`

## Formatos de placa

- `antigo`: 3 letras + 4 números, ex: `ABC-1234`
- `mercosul`: 3 letras + 1 número + 1 letra + 2 números, ex: `ABC1D23`
