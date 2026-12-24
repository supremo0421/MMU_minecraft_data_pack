"""GLB -> 우주선 -> 데이터팩. 사용: python build.py [완성.zip]   (numpy, scipy, pillow 필요, 1~2분)
중간 파일은 임시 폴더에 두고, 완성된 zip만 ../mmu_ship_datapack.zip (또는 지정한 파일)으로 복사한다.

vox, solid, plan : 참고 GLB를 블록 격자로 바꾼다
ship             : hull(선체) -> kit(가구 도구) -> frame(층·복도·홀) -> decks_*(방) 순서로 불러와 배를 만들고 걸어서 갈 수 있는지 등을 검사한다
pack             : pk(공통) + lifts, doors, mon(조종실 화면), fx(움직이는 장식)로 데이터팩을 쓴다
blockinfo.json   : 게임에서 읽어 둔 블록 성질(밝기, 충돌 높이). 검사와 조명 계산에 쓴다"""
import os,shutil,subprocess,sys,tempfile
here=os.path.dirname(os.path.abspath(__file__));out=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else os.path.join(here,'..','mmu_ship_datapack.zip'))
with tempfile.TemporaryDirectory() as t:
    for s in ('vox','solid','plan','ship','pack'):
        print('==',s,flush=True)
        subprocess.run([sys.executable,'-X','utf8','-B',os.path.join(here,s+'.py')],cwd=t,check=True)
    shutil.copy(os.path.join(t,'mmu_ship_datapack.zip'),out)
print('->',out)
