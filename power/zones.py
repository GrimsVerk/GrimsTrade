"""The desk's price zones: EIC code at ENTSO-E, country (for holidays), when its auction closes, and which zones it trades with.

Closing times are local clock times on the day before delivery (RULES.md section 1). Day-ahead zones of the single European
auction (SDAC) close at 12:00 Brussels time. Zones outside it close earlier: Switzerland and Serbia 11:00, North Macedonia 10:35
(one source says 10:00, so 10:00 is used), Montenegro 10:15.
Great Britain is left out: ENTSO-E no longer gets its day-ahead prices."""
import datetime as D
from zoneinfo import ZoneInfo
CET=ZoneInfo('Europe/Brussels')
#        EIC code             holidays  neighbours (first three matter most)
ZONES={
 'AT':  ('10YAT-APG------L', 'AT', 'DE HU IT-N CZ SI CH'),
 'BE':  ('10YBE----------2', 'BE', 'FR NL DE'),
 'BG':  ('10YCA-BULGARIA-R', 'BG', 'RO GR RS MK'),
 'HR':  ('10YHR-HEP------M', 'HR', 'SI HU RS'),
 'CZ':  ('10YCZ-CEPS-----N', 'CZ', 'DE SK PL AT'),
 'DK1': ('10YDK-1--------W', 'DK', 'DE NO2 SE3 DK2 NL'),
 'DK2': ('10YDK-2--------M', 'DK', 'SE4 DE DK1'),
 'EE':  ('10Y1001A1001A39I', 'EE', 'FI LV LT'),
 'FI':  ('10YFI-1--------U', 'FI', 'SE3 SE1 EE NO4'),
 'FR':  ('10YFR-RTE------C', 'FR', 'DE BE ES IT-N CH'),
 'DE':  ('10Y1001A1001A82H', 'DE', 'FR NL DK1 AT PL CZ CH NO2'),       # DE-LU: Germany and Luxembourg
 'GR':  ('10YGR-HTSO-----Y', 'GR', 'BG IT-S MK'),
 'HU':  ('10YHU-MAVIR----U', 'HU', 'AT SK RO HR RS SI'),
 'IE':  ('10Y1001A1001A59C', 'IE', 'FR NL BE'),                        # all-island market (SEM); no price link we can see besides Britain
 'IT-N':('10Y1001A1001A73I', 'IT', 'FR IT-CN CH AT SI'),
 'IT-CN':('10Y1001A1001A70O','IT', 'IT-N IT-CS IT-SA'),
 'IT-CS':('10Y1001A1001A71M','IT', 'IT-CN IT-S IT-SA ME'),
 'IT-S':('10Y1001A1001A788', 'IT', 'IT-CS IT-CA GR'),
 'IT-CA':('10Y1001C--00096J','IT', 'IT-S IT-SI IT-CS'),
 'IT-SI':('10Y1001A1001A75E','IT', 'IT-CA IT-S IT-CS'),
 'IT-SA':('10Y1001A1001A74G','IT', 'IT-CS IT-CN IT-S'),
 'LV':  ('10YLV-1001A00074', 'LV', 'EE LT FI'),
 'LT':  ('10YLT-1001A0008Q', 'LT', 'LV SE4 PL EE'),
 'ME':  ('10YCS-CG-TSO---S', 'ME', 'RS IT-CS HR'),
 'NL':  ('10YNL----------L', 'NL', 'DE BE NO2 DK1'),
 'MK':  ('10YMK-MEPSO----8', 'MK', 'GR BG RS'),
 'NO1': ('10YNO-1--------2', 'NO', 'NO2 SE3 NO5 NO3'),
 'NO2': ('10YNO-2--------T', 'NO', 'DE NO1 NL DK1 NO5'),
 'NO3': ('10YNO-3--------J', 'NO', 'SE2 NO4 NO1 NO5'),
 'NO4': ('10YNO-4--------9', 'NO', 'SE1 NO3 SE2 FI'),
 'NO5': ('10Y1001A1001A48H', 'NO', 'NO2 NO1 NO3'),
 'PL':  ('10YPL-AREA-----S', 'PL', 'DE CZ SE4 SK LT'),
 'PT':  ('10YPT-REN------W', 'PT', 'ES FR'),
 'RO':  ('10YRO-TEL------P', 'RO', 'HU BG RS'),
 'RS':  ('10YCS-SERBIATSOV', 'RS', 'HU RO BG HR ME MK'),
 'SK':  ('10YSK-SEPS-----K', 'SK', 'CZ HU PL'),
 'SI':  ('10YSI-ELES-----O', 'SI', 'AT HR IT-N HU'),
 'ES':  ('10YES-REE------0', 'ES', 'PT FR'),
 'SE1': ('10Y1001A1001A44P', 'SE', 'SE2 NO4 FI'),
 'SE2': ('10Y1001A1001A45N', 'SE', 'SE1 SE3 NO3 NO4'),
 'SE3': ('10Y1001A1001A46L', 'SE', 'SE2 SE4 NO1 FI DK1'),
 'SE4': ('10Y1001A1001A47J', 'SE', 'SE3 DK2 DE PL LT'),
 'CH':  ('10YCH-SWISSGRIDZ', 'CH', 'DE FR IT-N AT'),
}
CLOSE={'CH':D.time(11),'RS':D.time(11),'MK':D.time(10),'ME':D.time(10,15)}; SDAC=D.time(12)
THIN=('ME','MK','RS')   # small markets: one megawatt could move the price, so their paper profit counts for less
def closes(zone,day):
    """When the auction for delivery day `day` closes, in UTC."""
    return D.datetime.combine(day-D.timedelta(1),CLOSE.get(zone,SDAC),CET).astimezone(D.UTC)
def lock_by(zone,day):
    """The last moment a forecast for this zone still counts: ten minutes before the auction closes, and never after 10:00 UTC."""
    return min(closes(zone,day)-D.timedelta(minutes=10),D.datetime.combine(day-D.timedelta(1),D.time(10),D.UTC))
if __name__=='__main__':
    for d in (D.date(2027,1,15),D.date(2027,7,15)): print(d,{z:lock_by(z,d).strftime('%H:%M') for z in ('DE',*CLOSE)})
    assert len({v[0] for v in ZONES.values()})==len(ZONES) and all(len(v[0])==16 and all(n in ZONES and n!=k for n in v[2].split()) for k,v in ZONES.items()); print(len(ZONES),'zones')
