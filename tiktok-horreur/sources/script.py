# Narration exacte + découpage. "|" = coupe de sous-titre ; "#" = coupe de prise de voix (silence volontaire)
# voix : n = narrateur, i = interphone (vrai Adam), v1/v2/v3 = Un/Deux/Trois
ORIG={
1:"Ma sonnette connectée reconnaît les visages. Lundi, à trois heures douze du matin, elle m'a envoyé une notification. « Adam vient de rentrer. » Le problème, c'est qu'Adam, c'est moi. Et que je l'ai lue depuis mon lit.",
2:"Je vis seul. J'ai fait le tour de la maison. Personne. J'ai pensé à un bug, et je me suis rendormi.",
3:"Mardi, trois heures douze. « Adam vient de rentrer. » Cette fois, j'ai entendu la porte se refermer. Doucement. Comme quand on ne veut réveiller personne.",
4:"Mercredi, je n'ai pas dormi. J'ai attendu, le téléphone dans la main. Trois heures douze. J'ai ouvert la vidéo. Un homme marchait vers ma porte, pieds nus. Il avait mon pyjama. Il avait mon visage. Juste avant d'entrer, il a regardé la caméra. Et il a souri, comme s'il savait que je regardais.",
5:"C'est là que j'ai vu une ligne, en bas de l'application. Une ligne que je n'avais jamais remarquée. « Personnes à l'intérieur : trois. »",
6:"Trois. Lundi, mardi, mercredi. Ils étaient tous entrés. Aucun n'était ressorti.",
7:"Mais quelque chose clochait. Avec moi, on aurait dû être quatre. Alors j'ai remonté l'historique, jusqu'à lundi. Et j'ai trouvé une vidéo que je n'avais pas vue. Trois heures onze. Une minute avant la première alerte. « Adam vient de sortir. »",
8:"On me voit quitter la maison. Pieds nus. En pleurs. Je cours vers la forêt, et je ne reviens pas. Une minute plus tard, quelqu'un rentre à ma place. Il monte l'escalier. Il se couche dans mon lit.",
9:"Le premier à être entré, c'était moi.",
10:"À cet instant, on a sonné. Sur l'écran, il y avait Adam. Le vrai. Maigre, couvert de terre. Il s'est approché du micro, et il a chuchoté : « Surtout, ne les laisse pas compter. »",
11:"Derrière moi, dans le noir, une voix a dit : « Un. » C'était ma voix. Plus près, une autre a dit : « Deux. » Et ma bouche s'est ouverte toute seule. « Trois. »"}
SUBS={
1:"Ma sonnette connectée | reconnaît les visages. | Lundi, à trois heures | douze du matin, | elle m'a envoyé | une notification. | « Adam vient de rentrer. » | Le problème, | c'est qu'Adam, | c'est moi. | Et que je l'ai lue | depuis mon lit.",
2:"Je vis seul. | J'ai fait le tour | de la maison. Personne. | J'ai pensé à un bug, | et je me suis rendormi.",
3:"Mardi, trois heures douze. | « Adam vient de rentrer. » | Cette fois, | j'ai entendu la porte | se refermer. Doucement. | Comme quand on ne veut | réveiller personne.",
4:"Mercredi, je n'ai pas dormi. | J'ai attendu, | le téléphone dans la main. | Trois heures douze. | J'ai ouvert la vidéo. | Un homme marchait | vers ma porte, | pieds nus. | Il avait mon pyjama. | Il avait mon visage. | Juste avant d'entrer, | il a regardé la caméra. | Et il a souri, | comme s'il savait | que je regardais.",
5:"C'est là que | j'ai vu une ligne, | en bas de l'application. | Une ligne que je | n'avais jamais remarquée. | « Personnes à l'intérieur : trois. »",
6:"Trois. Lundi, mardi, mercredi. | Ils étaient tous entrés. | Aucun n'était ressorti.",
7:"Mais quelque chose clochait. | Avec moi, | on aurait dû être quatre. | Alors j'ai remonté | l'historique, jusqu'à lundi. | Et j'ai trouvé une vidéo | que je n'avais pas vue. | Trois heures onze. | Une minute avant | la première alerte. | « Adam vient de sortir. »",
8:"On me voit | quitter la maison. | Pieds nus. En pleurs. | Je cours vers la forêt, | et je ne reviens pas. | Une minute plus tard, | quelqu'un rentre | à ma place. | Il monte l'escalier. | Il se couche | dans mon lit.",
9:"Le premier à être entré, | c'était moi.",
10:"À cet instant, | on a sonné. | Sur l'écran, | il y avait Adam. | Le vrai. | Maigre, couvert de terre. | Il s'est approché du micro, | et il a chuchoté : | « Surtout, ne les | laisse pas compter. »",
11:"Derrière moi, | dans le noir, | une voix a dit : | « Un. » | C'était ma voix. | Plus près, | une autre a dit : | « Deux. » | Et ma bouche | s'est ouverte toute seule. | « Trois. »"}
import re
PUN={'«','»',':'}
def words(s):
    return [w for w in s.replace('|',' ').split() if w not in PUN]
def chunks(n):
    out=[];k=0
    for c in SUBS[n].split('|'):
        c=c.strip();m=len(words(c));out.append(dict(text=c,i0=k,i1=k+m));k+=m
    return out
for n in ORIG:
    assert ' '.join(SUBS[n].replace('|',' ').split())==ORIG[n],n
if __name__=='__main__':
    tot=0
    for n in ORIG:
        tot+=len(words(ORIG[n]))
        for c in chunks(n):
            m=c['i1']-c['i0']
            if not 2<=m<=5:print(n,m,c['text'])
    print('mots',tot)
