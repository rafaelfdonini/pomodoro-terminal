# Pomodoro Terminal

Timer Pomodoro para o terminal, com interface visual no console usando [Rich](https://github.com/Textualize/rich).

## Funcionalidades

- Sessões de foco de 25 minutos
- Pausas curtas (5 min) e longas (15 min a cada 4 pomodoros)
- Barra de progresso e contagem regressiva em tempo real
- Pausa e retomada com barra de espaço
- Log de sessões salvo em `log.json`
- Beep sonoro ao fim de cada sessão

## Requisitos

- Python 3.8+
- Windows (usa `winsound` e `msvcrt`)

## Instalação

```bash
pip install -r requirements.txt
```

## Uso

```bash
python main.py
```

### Controles

| Tecla   | Ação          |
|---------|---------------|
| Espaço  | Pausar/Retomar |
| S       | Pular sessão  |
| Q       | Sair          |
