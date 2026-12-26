nl = '\n'
def art(name, a): return f'const {name}: str = """\n' + '\n'.join('    ' + ''.join('.123'[v] for v in r) for r in a) + '\n    """\n'
