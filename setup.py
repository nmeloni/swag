import os, sys


swag_msg = "\n# enable swag to be called from anywhere\n"
swag_d = os.path.join(os.getcwd(),'swag/')
bashrc = os.path.join(os.path.expanduser('~'),'.bashrc')
export = 'export PYTHONPATH="${{PYTHONPATH}}:{}"'.format(swag_d)


try:
    with open(bashrc,'a') as f:
        if ('PYTHONPATH' not in os.environ) or (swag_d not in os.environ['PYTHONPATH']):
            f.write('{}{}'.format(swag_msg,export))
            print('''type
    source ~/.bashrc
to update PYTHONPATH''')
            
except FileNotFoundError:
    print("[.bashrc err] Could not open {}".format(bashrc))

try:
    os.symlink(os.path.join(swag_d,'swag'), '/usr/local/bin/swag')
except FileExistsError:
    print("File exists: '/home/meloni/Git/swag/swag/swag' -> '/usr/local/bin/swag'")

    
