"""Rename the user-visible word 'package' to 'Set'. Usage: python rename_set.py <in.html> <out.html>"""
import sys
REPL = [
 ("📦 Package ${cp.i+1} · ", "📦 Set ${cp.i+1} · "),
 ("All ${c.packages.length} packages together", "All ${c.packages.length} sets together"),
 ("<h2>📦 Packages</h2><button class=\"btn sm\" data-act=\"addPackage\">+ New package</button>", "<h2>📦 Sets</h2><button class=\"btn sm\" data-act=\"addPackage\">+ New set</button>"),
 ("Each time the client buys a new set of sessions, add a new package. Every package keeps its own sessions and payment.", "Each time the client buys a new bunch of sessions, add a new set. Every set keeps its own sessions and payment."),
 ("📦 Package ${idx+1} <span", "📦 Set ${idx+1} <span"),
 ("Number of sessions in this package", "Number of sessions in this set"),
 ("Delete this package</button>", "Delete this set</button>"),
 ("msg='Package now has '", "msg='Set now has '"),
 ("How many sessions in this new package?", "How many sessions in this new set?"),
 ("toast('Package '+c.packages.length+' added')", "toast('Set '+c.packages.length+' added')"),
 ("confirm('Delete Package '+(i+1)+' with its sessions", "confirm('Delete Set '+(i+1)+' with its sessions"),
 ("'Type','Package','Record'", "'Type','Set','Record'"),
 ("const pn='Package '+(i+1);", "const pn='Set '+(i+1);"),
]
s = open(sys.argv[1], encoding='utf-8', newline='').read()
for old, new in REPL:
    assert s.count(old) == 1, f'not found exactly once: {old[:60]!r} ({s.count(old)})'
    s = s.replace(old, new)
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('renamed', len(REPL))
