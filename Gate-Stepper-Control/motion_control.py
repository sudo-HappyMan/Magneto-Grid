"""Small serial console for the ATmega1284P motion firmware."""
import argparse
import json
import time

try:
    import serial
    from serial.tools import list_ports
except ImportError as exc:
    raise SystemExit('Install pyserial: python -m pip install -r requirements.txt') from exc


def command(text):
    words = text.strip().upper().split()
    if not words:
        return None
    simple = {'STATUS', 'STOP', 'ZERO', 'REZERO', 'HOME', 'TILT25'}
    paired = {'GATE OPEN', 'GATE CLOSE', 'GATE FEED', 'MAGNET ON', 'MAGNET OFF'}
    if ' '.join(words) in simple | paired:
        return ' '.join(words)
    if len(words) == 2 and words[0] in {'MOVE', 'CALJOG', 'SPEED'}:
        value = float(words[1])
        if words[0] == 'MOVE' and -40 <= value <= 40:
            return f'MOVE {value:g}'
        if words[0] == 'CALJOG' and 0 < abs(value) <= 5:
            return f'CALJOG {value:g}'
        if words[0] == 'SPEED' and value.is_integer() and 1 <= value <= 100:
            return f'SPEED {int(value)}'
    if len(words) == 3 and words[:2] == ['GATE', 'ANGLE']:
        value = float(words[2])
        if value.is_integer() and 0 <= value <= 43:
            return f'GATE ANGLE {int(value)}'
    raise ValueError('Unknown command or angle out of range. Type help for the short list.')


def show_ports():
    for port in list_ports.comports():
        print(f'{port.device:8} {port.description}')


def read_lines(board, seconds=0.6):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        line = board.readline().decode('utf-8', errors='replace').strip()
        if not line:
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            print(line)
            continue
        if event.get('type') == 'status':
            print('angle:', event.get('angle'), 'target:', event.get('target'),
                  'gate:', event.get('gate'), 'magnet:', event.get('magnet'),
                  'zero set:', event.get('zero'))
        else:
            print(event.get('type', 'board') + ':', event.get('message', event))


def main():
    parser = argparse.ArgumentParser(description='Direct controls for the ATmega1284P board')
    parser.add_argument('--list', action='store_true', help='show available COM ports')
    parser.add_argument('--port', help='COM port, for example COM6')
    args = parser.parse_args()
    if args.list:
        show_ports()
        return
    if not args.port:
        parser.error('choose --port COMx or use --list')
    print('Close the research console and Arduino Serial Monitor before connecting.')
    with serial.Serial(args.port, 115200, timeout=0.15) as board:
        time.sleep(2)
        read_lines(board)
        board.write(b'STATUS\n')
        read_lines(board)
        print('Type help for commands, or quit to disconnect.')
        while True:
            try:
                entered = input('motion> ').strip()
            except (KeyboardInterrupt, EOFError):
                print()
                break
            if entered.lower() in {'quit', 'exit'}:
                break
            if entered.lower() == 'help':
                print('status, zero, rezero, caljog +/-5, move -40..40, home, tilt25,')
                print('speed 1..100, gate open/close/angle 0..43/feed, magnet on/off, stop')
                continue
            try:
                outgoing = command(entered)
            except ValueError as error:
                print(error)
                continue
            if outgoing:
                board.write((outgoing + '\n').encode('ascii'))
                read_lines(board)


if __name__ == '__main__':
    main()
