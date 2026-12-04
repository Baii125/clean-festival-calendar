from datetime import date,timedelta
from pathlib import Path
from collections import Counter
from lunar_python import Solar
import hashlib

LUNAR={(1,15):"元宵节",(2,2):"龙抬头",(3,3):"上巳节",(7,7):"七夕节",(7,15):"中元节",(9,9):"重阳节",(10,1):"寒衣节",(10,15):"下元节",(12,8):"腊八节",(12,23):"北方小年",(12,24):"南方小年"}
FIXED={(2,14):"情人节",(3,8):"妇女节",(3,12):"植树节",(4,1):"愚人节",(5,4):"青年节",(6,1):"儿童节",(9,10):"教师节",(10,31):"万圣夜",(11,1):"万圣节",(12,24):"平安夜",(12,25):"圣诞节"}
def generate():
    events=[]
    terms=[]
    holidays=[]
    day=date(2026,1,1)
    end=date(max(2036,date.today().year+10),12,31)
    while day<=end:
        nxt=day+timedelta(days=1)
        l=Solar.fromYmd(day.year,day.month,day.day).getLunar()
        n=Solar.fromYmd(nxt.year,nxt.month,nxt.day).getLunar()
        term=l.getJieQi()
        if term: terms.append((day,term))
        legal={(1,1):"春节",(5,5):"端午节",(8,15):"中秋节"}.get((l.getMonth(),l.getDay())) or {(1,1):"元旦",(5,1):"劳动节",(10,1):"国庆节"}.get((day.month,day.day))
        if term=="清明": legal="清明节"
        if legal: holidays.append((day,legal))
        names=[FIXED.get((day.month,day.day)),LUNAR.get((l.getMonth(),l.getDay()))]
        if n.getMonth()==1 and n.getDay()==1: names.append("除夕")
        if n.getJieQi()=="清明": names.append("寒食节")
        if day.month==5 and day.weekday()==6 and 8<=day.day<=14: names.append("母亲节")
        if day.month==6 and day.weekday()==6 and 15<=day.day<=21: names.append("父亲节")
        if day.month==11 and day.weekday()==3 and 22<=day.day<=28: names.append("感恩节")
        events.extend((day,name) for name in names if name)
        day=nxt
    counts=Counter(y.year for y,name in events)
    assert all(counts[y]==27 for y in range(2026,end.year+1)),counts
    assert all(sum(d.year==y for d,n in terms)==24 for y in range(2026,end.year+1))
    write(events,"festivals.ics","民间节日")
    write(terms,"solar-terms.ics","二十四节气")
    from holiday_schedule import schedule
    arrangements=schedule()
    covered={(day,festival) for day,name in arrangements if name.endswith("·放假") for festival in name.removesuffix("·放假").split("、")}
    holidays=[(day,name) for day,name in holidays if (day,name) not in covered]
    write(holidays+arrangements,"holidays.ics","中国法定节假日")

def write(events,filename,title):
    lines=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//Clean Festival Calendar//CN","CALSCALE:GREGORIAN",f"X-WR-CALNAME:{title}"]
    spans=[]
    for name in sorted({name for _,name in events}):
        for day in sorted({day for day,n in events if n==name}):
            if name.endswith("·放假") and spans and spans[-1][2]==name and spans[-1][1]==day:
                start,_,_=spans[-1]
                spans[-1]=(start,day+timedelta(days=1),name)
            else:
                spans.append((day,day+timedelta(days=1),name))
    for day,end_day,name in sorted(spans):
        uid=hashlib.sha256(f"{day}:{name}".encode()).hexdigest()[:32]
        lines.extend(["BEGIN:VEVENT",f"UID:{uid}@clean-festival-calendar","DTSTAMP:20261204T000000Z",f"DTSTART;VALUE=DATE:{day:%Y%m%d}",f"DTEND;VALUE=DATE:{end_day:%Y%m%d}",f"SUMMARY:{name.replace(chr(183), chr(32))}","TRANSP:TRANSPARENT","END:VEVENT"])
    lines.append("END:VCALENDAR")
    Path(filename).write_bytes(("\r\n".join(lines)+"\r\n").encode())
if __name__=="__main__": generate()
