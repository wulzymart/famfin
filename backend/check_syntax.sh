#!/bin/bash
cd /home/olawole/Projects/famfin/backend
export PYTHONPATH=/home/olawole/Projects/famfin/backend:$PYTHONPATH

python3 -c "
import sys
sys.path.insert(0, '.')
import ast

files = [
    'app/__init__.py',
    'app/config.py',
    'app/database.py',
    'app/main.py',
    'app/ai/__init__.py',
    'app/ai/provider_factory.py',
    'app/ai/providers/__init__.py',
    'app/ai/providers/base.py',
    'app/ai/providers/openrouter.py',
    'app/ai/providers/ollama.py',
    'app/routers/__init__.py',
    'app/routers/auth.py',
    'app/routers/transactions.py',
    'app/routers/categories.py',
    'app/routers/receipts.py',
    'app/routers/grocery.py',
    'app/routers/budgets.py',
    'app/routers/reminders.py',
    'app/routers/dashboard.py',
    'app/routers/ai.py',
    'app/routers/telegram.py',
    'app/services/__init__.py',
    'app/telegram/__init__.py',
    'app/utils/__init__.py',
]

all_ok = True
for f in files:
    try:
        with open(f) as fh:
            ast.parse(fh.read())
        print(f'  OK  {f}')
    except SyntaxError as e:
        print(f'  ERR {f}: {e}')
        all_ok = False

if all_ok:
    print()
    print('All files pass syntax check!')
else:
    print()
    print('Some files have syntax errors!')
    sys.exit(1)
"
