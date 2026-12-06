import os
CODE=os.path.dirname(os.path.abspath(__file__))
# cartella dati: corpora e lessici scaricati (vedi README)
DATA=os.environ.get('LA_DATA',os.path.join(os.path.dirname(CODE),'data'))
