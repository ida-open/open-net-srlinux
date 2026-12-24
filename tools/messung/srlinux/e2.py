from elib import *
print('### 2 ohne Terminal, Ausgabe anstossen'); fresh()
for rem in ('sr_cli', 'sr_cli -d'): a = RAW(rem); print('  SSH-Befehl', rem, '->', a.rd(4)[:130], 'Ende', a.p.poll()); a.kill()
for c in ('tree flat from running /', 'tree detail', 'info detail from running /', 'info from state /', 'info from state / interface *'):
    a = RAW(); a.w(c.encode() + b'\n'); t = time.monotonic(); b = a.rd(5, quiet=1.2); a.eof(); r = a.rd(5); print(f'  {c}: bei offener Eingabe {len(b)}, danach noch {len(r)} Byte', (b or r)[:60], flush=True); a.kill()
