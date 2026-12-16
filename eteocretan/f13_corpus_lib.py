# F13: Greek alphabet -> Latin letters for conv.key (table of the protocol, section 2.1)
import unicodedata
GR={'α':'a','β':'b','γ':'g','δ':'d','ε':'e','ζ':'z','η':'e','θ':'t','ι':'i','κ':'k','λ':'l','μ':'m','ν':'n','ξ':'ks','ο':'o',
    'π':'p','ρ':'r','σ':'s','ς':'s','τ':'t','υ':'u','φ':'p','χ':'k','ψ':'ps','ω':'o','ϝ':'w'}
def latin(s):
    s=unicodedata.normalize('NFD',s.lower()); s=''.join(c for c in s if unicodedata.category(c)!='Mn')
    s=''.join(GR.get(c,c) for c in s)
    return s.replace('x','ks')          # Latin x of the editions = Greek xi (Praisos 3: Conway Ξ = Wikipedia x)
