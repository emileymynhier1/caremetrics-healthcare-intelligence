"""Run from cron or Task Scheduler. Generates files locally; sends no messages."""
from datetime import date,timedelta
import calendar
from pathlib import Path
from sqlalchemy import text
from backend.db import engine,ROOT
from backend.analytics import rows
from backend.reports import pdf_report
from backend.main import log

def main():
    today=date.today();out=ROOT/'reports/scheduled';out.mkdir(exist_ok=True)
    for s in rows("SELECT * FROM report_schedule WHERE next_due<=:d",{'d':today.isoformat()}):
        data=pdf_report(s['report_type'],'050133');path=out/(s['id']+'-'+s['next_due']+'.pdf');tmp=path.with_suffix('.tmp');tmp.write_bytes(data);tmp.replace(path)
        due=date.fromisoformat(s['next_due'])
        while due<=today:
            if s['cadence']=='weekly':due+=timedelta(days=7)
            else:
                year=due.year+(due.month==12);month=due.month%12+1;due=date(year,month,min(due.day,calendar.monthrange(year,month)[1]))
        with engine.begin() as c:
            c.execute(text("UPDATE report_schedule SET next_due=:due,status='generated' WHERE id=:id"),{'due':due.isoformat(),'id':s['id']});log(c,'administrator','schedule.generated',s['id'],str(path.relative_to(ROOT)))
        print(path)
if __name__=='__main__':main()
