from datetime import date,timedelta
from urllib.request import urlopen
import json

SOURCE="https://raw.githubusercontent.com/lanceliao/china-holiday-calender/master/holidayAPI.json"
ALLOWED={"元旦","春节","清明节","劳动节","端午节","中秋节","国庆节"}
def schedule():
    with urlopen(SOURCE,timeout=30) as response:
        years=json.load(response)["Years"]
    assert str(date.today().year) in years
    events=set()
    for year,items in years.items():
        if int(year)<2026: continue
        seen=set()
        for item in items:
            names=set(item["Name"].split("、"))
            assert names and names<=ALLOWED and not seen.intersection(names)
            seen.update(names)
            start=date.fromisoformat(item["StartDate"])
            end=date.fromisoformat(item["EndDate"])
            duration=(end-start).days+1
            assert 1<=duration<=15 and duration==item["Duration"]
            assert start.year in (int(year)-1,int(year)) and end.year==int(year)
            for i in range(duration):
                events.add((start+timedelta(days=i),item["Name"]+"·放假"))
            for raw in item["CompDays"]:
                day=date.fromisoformat(raw)
                assert day.year==int(year)
                events.add((day,"调休上班"))
        assert seen==ALLOWED
    assert events
    assert not ({d for d,n in events if n=="调休上班"} & {d for d,n in events if n.endswith("·放假")})
    return sorted(events)
