"""Which weather grid cells speak for which price zone. python masks.py  writes masks.json (small, ours, shipped with the desk).
Shapes: bidding zones from the package entsoe-py (MIT licence); Ireland, Montenegro and North Macedonia from Natural Earth (public domain).
temp: cells near cities, weighted by people. wind: cells near the main wind regions where the fleet is concentrated, else the whole zone.
sun: the whole zone. sea: offshore wind farms, else the same as wind. City sizes and wind regions are rough, typed in by hand."""
import json,sys,numpy as np
LA=np.arange(71,34.4,-.5); LO=np.arange(-11,31.1,.5)
CITIES='''AT|Wien 48.2 16.4 2.0;Graz 47.1 15.4 .45;Linz 48.3 14.3 .5;Salzburg 47.8 13.0 .3;Innsbruck 47.3 11.4 .25;Klagenfurt 46.6 14.3 .2
BE|Bruxelles 50.85 4.35 2.1;Antwerpen 51.2 4.4 1.1;Gent 51.05 3.7 .6;Liege 50.6 5.6 .7;Charleroi 50.4 4.4 .5
BG|Sofia 42.7 23.3 1.5;Plovdiv 42.15 24.75 .55;Varna 43.2 27.9 .4;Burgas 42.5 27.5 .3;Ruse 43.85 25.95 .2
HR|Zagreb 45.8 16.0 1.1;Split 43.5 16.45 .35;Rijeka 45.35 14.4 .25;Osijek 45.55 18.7 .2
CZ|Praha 50.1 14.4 2.2;Brno 49.2 16.6 .8;Ostrava 49.8 18.3 .9;Plzen 49.75 13.4 .35;Hradec 50.2 15.8 .4
DK1|Aarhus 56.15 10.2 .9;Aalborg 57.05 9.9 .4;Odense 55.4 10.4 .5;Esbjerg 55.5 8.45 .3
DK2|Kobenhavn 55.7 12.5 2.0;Naestved 55.3 11.8 .4
EE|Tallinn 59.45 24.75 .65;Tartu 58.4 26.7 .2;Parnu 58.4 24.5 .1
FI|Helsinki 60.2 24.9 1.6;Tampere 61.5 23.8 .45;Turku 60.45 22.3 .4;Oulu 65.0 25.5 .3;Jyvaskyla 62.25 25.75 .25;Kuopio 62.9 27.7 .2;Vaasa 63.1 21.6 .2
FR|Paris 48.85 2.35 12.;Lyon 45.75 4.85 2.6;Marseille 43.3 5.4 1.9;Lille 50.6 3.1 2.2;Toulouse 43.6 1.45 1.4;Bordeaux 44.85 -.6 1.3;Nantes 47.2 -1.55 1.1;Strasbourg 48.6 7.75 .9;Rennes 48.1 -1.7 .9;Rouen 49.45 1.1 1.0;Nancy 48.7 6.2 .9;Montpellier 43.6 3.9 .8;Clermont 45.8 3.1 .6;Dijon 47.3 5.0 .5;Nice 43.7 7.3 1.0;Tours 47.4 .7 .6
DE|Berlin 52.5 13.4 4.7;Hamburg 53.55 10.0 3.2;Munchen 48.15 11.6 3.0;Koln 50.95 7.0 3.6;Essen 51.5 7.1 5.2;Frankfurt 50.1 8.7 2.8;Stuttgart 48.8 9.2 2.8;Leipzig 51.35 12.4 1.6;Dresden 51.05 13.7 1.3;Hannover 52.4 9.7 1.6;Nurnberg 49.45 11.1 1.6;Bremen 53.1 8.8 1.2;Mannheim 49.5 8.5 1.8;Kassel 51.3 9.5 .9;Bielefeld 52.0 8.5 1.4;Freiburg 48.0 7.85 .9;Rostock 54.1 12.1 .5;Kiel 54.3 10.1 .7;Luxembourg 49.6 6.1 .6;Saarbrucken 49.25 7.0 .8
GR|Athina 37.98 23.7 3.7;Thessaloniki 40.65 22.95 1.1;Patra 38.25 21.75 .3;Irakleio 35.3 25.1 .3;Larisa 39.65 22.4 .3
HU|Budapest 47.5 19.05 3.0;Debrecen 47.5 21.6 .4;Szeged 46.25 20.15 .35;Miskolc 48.1 20.8 .35;Pecs 46.1 18.2 .3;Gyor 47.7 17.65 .35
IE|Dublin 53.35 -6.25 2.0;Belfast 54.6 -5.95 1.0;Cork 51.9 -8.5 .45;Galway 53.3 -9.05 .2;Limerick 52.65 -8.6 .25
IT-N|Milano 45.5 9.2 5.0;Torino 45.05 7.7 1.8;Genova 44.4 8.95 .8;Bologna 44.5 11.35 1.2;Verona 45.45 11.0 1.0;Venezia 45.5 12.2 1.6;Brescia 45.55 10.2 1.3;Trento 46.1 11.1 .5;Udine 46.05 13.25 .6;Parma 44.8 10.3 .9;Bergamo 45.7 9.7 1.1
IT-CN|Firenze 43.8 11.25 1.5;Pisa 43.7 10.5 .9;Ancona 43.6 13.4 .6;Pesaro 43.8 12.8 .3
IT-CS|Roma 41.9 12.5 4.3;Napoli 40.9 14.3 4.2;Pescara 42.45 14.2 .7;Perugia 43.1 12.4 .5;Latina 41.5 12.9 .5;Salerno 40.7 14.8 .8
IT-S|Bari 41.1 16.9 1.2;Foggia 41.45 15.55 .4;Taranto 40.45 17.25 .5;Lecce 40.35 18.2 .6;Potenza 40.65 15.8 .3;Campobasso 41.55 14.65 .2
IT-CA|Cosenza 39.3 16.25 .5;Catanzaro 38.9 16.6 .4;Reggio 38.1 15.65 .5
IT-SI|Palermo 38.1 13.35 1.2;Catania 37.5 15.1 1.1;Messina 38.2 15.5 .5;Siracusa 37.1 15.25 .4;Agrigento 37.3 13.6 .4
IT-SA|Cagliari 39.25 9.1 .5;Sassari 40.7 8.55 .3;Olbia 40.9 9.5 .15
LV|Riga 56.95 24.1 1.0;Daugavpils 55.9 26.5 .1;Liepaja 56.5 21.0 .1
LT|Vilnius 54.7 25.3 .75;Kaunas 54.9 23.9 .4;Klaipeda 55.7 21.15 .2;Siauliai 55.9 23.3 .15
ME|Podgorica 42.45 19.25 .25;Niksic 42.8 18.95 .08;Bar 42.1 19.1 .1
NL|Amsterdam 52.35 4.9 2.6;Rotterdam 51.9 4.5 3.0;Utrecht 52.1 5.1 1.0;Eindhoven 51.45 5.5 1.2;Groningen 53.2 6.55 .5;Arnhem 52.0 5.9 1.0;Zwolle 52.5 6.1 .6;Maastricht 50.85 5.7 .6
MK|Skopje 42.0 21.45 .6;Bitola 41.05 21.35 .1;Tetovo 42.0 20.95 .15
NO1|Oslo 59.9 10.75 1.5;Hamar 60.8 11.1 .2;Fredrikstad 59.2 10.95 .3
NO2|Stavanger 58.95 5.75 .4;Kristiansand 58.15 8.0 .2;Skien 59.2 9.6 .25;Drammen 59.75 10.2 .2
NO3|Trondheim 63.4 10.4 .3;Alesund 62.45 6.2 .15;Molde 62.75 7.15 .08
NO4|Tromso 69.65 18.95 .1;Bodo 67.3 14.4 .06;Narvik 68.4 17.4 .05;Mo 66.3 14.15 .05
NO5|Bergen 60.4 5.3 .45;Sogndal 61.2 7.1 .05
PL|Warszawa 52.25 21.0 3.2;Katowice 50.25 19.0 3.0;Krakow 50.05 19.95 1.5;Lodz 51.75 19.45 1.0;Wroclaw 51.1 17.05 1.2;Poznan 52.4 16.9 1.0;Gdansk 54.35 18.6 1.2;Szczecin 53.4 14.55 .6;Lublin 51.25 22.55 .6;Bydgoszcz 53.1 18.0 .7;Bialystok 53.15 23.15 .4;Rzeszow 50.05 22.0 .6
PT|Lisboa 38.75 -9.15 2.9;Porto 41.15 -8.6 2.2;Coimbra 40.2 -8.4 .5;Faro 37.05 -7.95 .4;Braga 41.55 -8.4 .6
RO|Bucuresti 44.45 26.1 2.3;Cluj 46.75 23.6 .5;Timisoara 45.75 21.2 .5;Iasi 47.15 27.6 .5;Constanta 44.2 28.6 .45;Craiova 44.3 23.8 .4;Brasov 45.65 25.6 .45;Galati 45.45 28.05 .5
RS|Beograd 44.8 20.45 1.7;Novi 45.25 19.85 .4;Nis 43.3 21.9 .35;Kragujevac 44.0 20.9 .3
SK|Bratislava 48.15 17.1 .7;Kosice 48.7 21.25 .4;Zilina 49.2 18.75 .3;Banska 48.75 19.15 .25;Nitra 48.3 18.1 .3
SI|Ljubljana 46.05 14.5 .55;Maribor 46.55 15.65 .3;Koper 45.55 13.75 .12
ES|Madrid 40.4 -3.7 6.7;Barcelona 41.4 2.15 5.4;Valencia 39.45 -.4 1.8;Sevilla 37.4 -6.0 1.5;Malaga 36.75 -4.4 1.0;Bilbao 43.25 -2.95 1.0;Zaragoza 41.65 -.9 .75;Murcia 38.0 -1.1 1.2;Vigo 42.25 -8.7 .9;Valladolid 41.65 -4.7 .6;Oviedo 43.4 -5.85 .85;Granada 37.2 -3.6 .7;Alicante 38.35 -.5 1.2;Coruna 43.35 -8.4 .7
SE1|Lulea 65.6 22.15 .1;Kiruna 67.85 20.2 .03;Pitea 65.3 21.5 .05
SE2|Umea 63.8 20.3 .13;Sundsvall 62.4 17.3 .12;Ostersund 63.2 14.65 .06
SE3|Stockholm 59.35 18.05 2.4;Goteborg 57.7 11.95 1.1;Uppsala 59.85 17.65 .3;Orebro 59.3 15.2 .25;Linkoping 58.4 15.6 .3;Vasteras 59.6 16.55 .25;Jonkoping 57.8 14.2 .2;Gavle 60.7 17.15 .15;Karlstad 59.4 13.5 .15
SE4|Malmo 55.6 13.1 .9;Helsingborg 56.05 12.75 .3;Vaxjo 56.9 14.8 .15;Kalmar 56.65 16.3 .12;Halmstad 56.7 12.85 .15
CH|Zurich 47.4 8.55 2.0;Geneve 46.2 6.15 .8;Basel 47.55 7.6 .7;Bern 46.95 7.45 .8;Lausanne 46.5 6.65 .6;Lugano 46.0 8.95 .3;Luzern 47.05 8.3 .5'''
WIND=dict(DE='53.9 9.2 3;54.4 9.1 3;53.3 7.6 3;52.9 8.4 3;52.8 10 1.5;52.8 12.2 3;53.6 13 1.5;52.2 11.6 2.5;51.8 13.2 1.5;51.7 8.7 1.5;51.5 7 .8;50.2 7.4 1;51 10.5 1',FR='49.9 2.6 5;49.6 3.6 2;48.8 4.3 4;48.2 -3 1.2;47.3 -.8 1.3;46.4 .2 1.3;43.2 2.6 1.3;47.8 1.8 1',ES='42.8 -8 3.5;41.8 -4.6 4;41.7 -1.2 4;42.6 -2 2;39.3 -2 3;37 -4.8 2.5;36.4 -5.9 1.5;41.2 .7 1',AT='47.9 16.9 5;48.5 16.6 4;47.3 15.7 .5',RO='44.6 28.4 6;45 28 2;46.5 28 1',GR='38.2 24.2 3;41.1 25.7 2;37.3 22.6 1.5;38.6 22 1.5;35.2 25 1',PL='54.2 16.5 3;53.8 14.9 2;54.3 18 2;53.2 17.6 2;52.4 18.5 2;51.7 19.3 1.5;50 22 .7;54 21.8 .7',BG='43.5 28.2 5;42.6 26 .8',PT='40.8 -7.9 3;39.4 -9 2;41.5 -7.8 2;38.8 -8.9 .8',FI='64.6 25 3;63.5 23.5 3;62.3 21.6 2;65.7 25 1.5;61.5 21.8 .8',HR='43.6 16.4 3;44.2 15.4 2',RS='45 21 4',HU='47.8 17.2 4',BE='50.6 4.3 2;51.1 3.4 1.5;51.1 5 1',NL='53.2 6.4 1.5;52.6 5.6 2.5;51.6 4.1 1.5;53 4.9 1')
WIND.update({'IT-S':'41.4 15.5 4;41 15.9 2;40.8 15.7 2;41.7 14.7 1','IT-SI':'37.8 13 2;37.6 14 2;37.2 14.8 1','IT-CS':'41.1 15 3;42 14 1','IT-SA':'40.8 9 2;39.6 8.8 1','NO2':'58.6 6.3 3;58.2 7.5 1','NO3':'63.9 10 4;62.9 7.6 1','NO4':'70 25 1;66 13.5 2;69.7 19 1','SE1':'65.4 20.7 1','SE2':'63.5 17 3;62.6 15.5 2;64.5 18.5 2','SE3':'58.3 13.3 2;57.5 18.4 1;60.5 15 1;59 12.5 1','SE4':'56 14 1;57 14.5 1;56.8 12.8 1','DK1':'56.5 8.5 2;55.6 8.6 1.5;57.2 9.8 1.5','DK2':'54.9 11.6 1;55.4 11.7 1'})
SEA={'DE':'54 7;54.5 13.5','NL':'53 4;52 3.5','BE':'51.5 3','DK1':'56 7.5;55.5 7.5;56.5 11','DK2':'55 13;54.5 11.5','FR':'47 -2.5;50 0','SE4':'56 12.5','SE3':'57 18','PL':'55 17','NO2':'59 3','IE':'53 -6'}
FILE={'DE':'DE_LU','IT-N':'IT_NORD','IT-CN':'IT_CNOR','IT-CS':'IT_CSUD','IT-S':'IT_SUD','IT-CA':'IT_CALA','IT-SI':'IT_SICI','IT-SA':'IT_SARD',**{f'{c}{i}':f'{c}_{i}' for c in ('NO','SE','DK') for i in range(1,6)}}
def inside():
    import shapely; from zones import ZONES
    xx,yy=np.meshgrid(LO,LA); NE={f['properties']['ISO_A2_EH']:f for f in json.load(open('data/ne50.json'))['features']}; M={}
    for k in ZONES:
        if k in ('IE','ME','MK'): g=[shapely.from_geojson(json.dumps(NE[k]['geometry']))]+([shapely.box(-8.2,54,-5.4,55.4)] if k=='IE' else [])   # the Irish market includes the north
        else: g=[shapely.from_geojson(json.dumps(f['geometry'])) for f in json.load(open(f'shapes/geojson/{FILE.get(k,k)}.geojson'))['features']]
        m=np.zeros(xx.shape,bool); g=shapely.union_all([shapely.make_valid(x) for x in g])
        for eps in (0,.15,.3):   # a small zone may hold hardly any grid point: widen it
            m=shapely.contains_xy(shapely.buffer(g,eps) if eps else g,xx,yy)
            if m.sum()>=3: break
        M[k]=m; print(k,int(m.sum()),'cells',f'widened {eps}' if eps else '')
    return M
def near(y,x):   # bilinear weights of the four grid cells around a point
    r=np.clip((71-y)*2,0,len(LA)-1.001); c=np.clip((x+11)*2,0,len(LO)-1.001); i,j=int(r),int(c); u,v=r-i,c-j; return [(i,j,(1-u)*(1-v)),(i+1,j,u*(1-v)),(i,j+1,(1-u)*v),(i+1,j+1,u*v)]
def spread(pts,keep=None):
    w=np.zeros((len(LA),len(LO)))
    for y,x,s in pts:
        for i,j,a in near(y,x): w[i,j]+=s*a*(1 if keep is None or keep[i,j] else .3)   # sea cells next to a city count less
    return w/w.sum()
def group(M,cities=True):
    """Weights [zone,kind,lat,lon] for zones given as boolean cells; kinds temp, wind, sun, sea."""
    own={l.split('|')[0]:[tuple(map(float,c.split()[-3:])) for c in l.split('|')[1].split(';')] for l in CITIES.splitlines()}; K=list(M); W=np.zeros((len(K),4,len(LA),len(LO))); xx,yy=np.meshgrid(LO,LA)
    for k in K:
        for y,x,_ in own[k]: assert np.hypot(yy-y,(xx-x)*np.cos(np.radians(y)))[M[k]].min()<.8,(k,y,x)   # a city far outside its zone is a typing error
    pt=lambda t:[tuple(map(float,(q.split()+['1'])[:3])) for q in t.split(';')]
    for n,k in enumerate(K):
        u=M[k]/M[k].sum(); W[n,0]=.8*spread(own[k],M[k])+.2*u if cities else u; W[n,1]=.75*spread(pt(WIND[k]))+.25*u if k in WIND and cities else u; W[n,2]=u; W[n,3]=spread(pt(SEA[k])) if k in SEA else W[n,1]
    return W,own
KINDS=('temp','wind','sun','sea')
def save(K,W,f='masks.json'):   # one line per zone and kind: grid row, grid column, weight
    json.dump({'about':'weather cells per price zone: "row column weight; ..." on the 0.5 degree grid of masks.py, made by masks.py','zones':{k:{q:'; '.join(f'{r} {c} {W[n,m,r,c].astype("f4"):.9g}' for r,c in np.argwhere(W[n,m])) for m,q in enumerate(KINDS)} for n,k in enumerate(K)}},open(f,'w'),indent=1)
def read(f):
    """zones, row, col of every cell in use, weights [zone,kind,cell]."""
    z=json.load(open(f))['zones']; W=np.zeros((len(z),4,len(LA),len(LO)),'f4')
    for n,v in enumerate(z.values()):
        for m,q in enumerate(KINDS): x=np.array([c.split() for c in v[q].split(';')],'f8'); W[n,m,x[:,0].astype(int),x[:,1].astype(int)]=x[:,2]
    r,c=np.where(W.any((0,1))); return list(z),r,c,W[:,:,r,c]
if __name__=='__main__':
    M=inside(); W,own=group(M); save(list(M),W); print(W.shape,'cells used',len(read('masks.json')[1]))
