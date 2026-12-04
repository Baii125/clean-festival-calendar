from datetime import date,timedelta
# Sources: https://www.beijing.gov.cn/cs/gncs/zcwj/202603/t20260327_4568275.html
# https://www.shache.gov.cn/scx/c118335/202611/6dbd74b2ceba40f886c7decc9a81e527.shtml
DATA={
2026: ([(1,1,3,"元旦"),(2,15,23,"春节"),(4,4,6,"清明节"),(5,1,5,"劳动节"),(6,19,21,"端午节"),(9,25,27,"中秋节"),(10,1,7,"国庆节")],[(1,4),(2,14),(2,28),(5,9),(9,20),(10,10)]),
2027: ([(1,1,3,"元旦"),(2,5,13,"春节"),(4,3,5,"清明节"),(5,1,5,"劳动节"),(6,9,9,"端午节"),(9,15,15,"中秋节"),(10,1,7,"国庆节")],[(1,31),(2,14),(5,8),(9,26),(10,9)])
}
def schedule():
    events=[]
    for year,(breaks,workdays) in DATA.items():
        for month,start,end,name in breaks:
            events.extend((date(year,month,day),name+"·放假") for day in range(start,end+1))
        events.extend((date(year,m,d),"调休上班") for m,d in workdays)
    return events
