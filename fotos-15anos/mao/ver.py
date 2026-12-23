import sys, importlib
sys.path[:0] = ['.', 'mao']
n, lado, pasta = sys.argv[1], int(sys.argv[2]), sys.argv[3]; s = importlib.import_module('f' + n).edita(lado); s.salva(pasta); print(n, s.r.shape)
