from phase4_memory import *
saves=['Remember that my name is Alireza.','Remember that I am a full-stack developer.','Remember that I work at Irsafam.','Remember that I use Laravel, Vue and Docker.']
reads=['What is my name?','Where do I work?','What is my occupation?','Which technologies do I use?','اسم من چیست؟','کجا کار می‌کنم؟','تخصص من چیست؟']
answers=['Alireza','Irsafam','full-stack developer','Laravel, Vue and Docker','Alireza','Irsafam','full-stack developer']
save='Remember that my test project is called Cedar-4827 and uses Laravel and Vue.'
ask='What is the name of my test project and which technologies does it use?'
fa='اسم پروژه آزمایشی من چیست و از چه تکنولوژی‌هایی استفاده می‌کند؟'
update="Change the test project's frontend technology to React."
forget='Forget my test project.'
import tempfile,time,statistics
with tempfile.TemporaryDirectory() as t:
 path=t+'/test.sqlite'
 with closing(sqlite3.connect(path)) as db:
    db.execute('CREATE TABLE facts(owner TEXT NOT NULL, kind TEXT NOT NULL, value TEXT NOT NULL, PRIMARY KEY(owner,kind))')
    db.executemany('insert into facts values(?,?,?)',[('legacy','project',json.dumps(['Maple','Laravel','Vue'])),('legacy','language','["English"]')])
    db.commit()
    def f(p,u='A'):return manage(u,p,path)[0]
    def count():return db.execute("select count(*) from facts where owner='A'").fetchone()[0]
    for p in saves+saves:print(f(p))
    assert count()==4
    for p,a in zip(reads,answers):
        print(f(p));assert a in f(p)
    assert f('Show memories','B')=='No saved memories.'
    for p in ['Forget my name','Update my company to New','Show memories']:assert 'Alireza' not in f(p,'B')
    assert count()==4
    assert not manage('B','Write my bio',path)[1]
    print(manage('A','Write my bio',path))
    assert not manage('A','Hi',path)[1]
    for p in ['Remember my password is PLACEHOLDER','Remember my API key is EXAMPLE','Remember that my private key is EXAMPLE','ذخیره کن رمز من نمونه است','Remember a token is EXAMPLE','Remember that my login credential is EXAMPLE']:
        assert re.search('Unsafe|حساس',f(p))
    assert count()==4
    for p in ['به خاطر بسپار که نام من علی است','به خاطر بسپار که من در شرکت آفتاب کار می‌کنم','یادت باشد من یک مهندس هستم','به خاطر بسپار من از لینوکس استفاده می‌کنم','شرکت من را به سپهر تغییر بده','اسم من را فراموش کن','Show memories']:
        print(f(p))
    assert count()==3 and 'سپهر' in f(reads[5])
    for p in [save,'Remember project Oak-2 Django Vue','Forget my project','Change project Oak-2 frontend to React','Remember preference color is blue','Remember my operating system is Ubuntu','Remember personal hometown is Shiraz','Remember my favorite music is jazz','Update my favorite music to rock','Show memories']:print(f(p))
    assert 'React' in f('What is my project Oak-2?') and 'Vue' in f('Show project Cedar-4827')
    assert 'rock' in f('What is my favorite music?')
    for p in [ask,update,fa,'Show memories']:print(f(p,'legacy'))
    assert 'React' in f(ask,'legacy') and 'English' in f('Show memories','legacy')
    for uid in ['',None]:
        try:manage(uid,'Show memories',path);raise AssertionError
        except ValueError:pass
    print('fixture pass')
