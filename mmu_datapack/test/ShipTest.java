package t;
import net.fabricmc.fabric.api.client.gametest.v1.FabricClientGameTest;
import net.fabricmc.fabric.api.client.gametest.v1.context.*;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import java.nio.*;
import java.nio.file.*;
import java.util.*;

/** Runs the lines of <mmu.dir>/tests/<mode>.txt in a fresh superflat world; positions are ship coordinates (see README). */
public final class ShipTest implements FabricClientGameTest {
  static final int L=256,H=91,W=123,CX=112,C=61;
  static void log(String s){System.out.println("[MMU] "+s);}
  static void check(boolean b,String m){if(!b)throw new IllegalStateException("FAILED "+m);log("OK "+m);}
  static int[] rot(int r,int x,int z){return switch(r){case 0->new int[]{x,z};case 1->new int[]{-z,x};case 2->new int[]{-x,-z};default->new int[]{z,-x};};}
  static final float[] YAW={90,180,-90,0};
  TestServerContext sv;TestSingleplayerContext w;ClientGameTestContext c;final int[] base=new int[3];
  void cmd(String s){if(END&&!s.startsWith("execute in "))s="execute in minecraft:the_end run "+s;sv.runCommand(s);}
  int score(String n,String o){return sv.computeOnServer(s->{var b=s.getScoreboard();var ob=b.getObjective(o);var i=b.getPlayerScoreInfo(net.minecraft.world.scores.ScoreHolder.forNameOnly(n),ob);return i==null?-999:i.value();});}
  int count(String tag){return sv.computeOnServer(s->{int n=0;for(var e:lv(s).getAllEntities())if(e.entityTags().contains(tag))n++;return n;});}
  static void copy(Path a,Path b)throws Exception{try(var s=Files.walk(a)){for(Path p:(Iterable<Path>)s::iterator){if(p.getFileName().toString().equals("session.lock"))continue;Path q=b.resolve(a.relativize(p).toString());if(Files.isDirectory(p))Files.createDirectories(q);else Files.copy(p,q,StandardCopyOption.REPLACE_EXISTING);}}}
  static void wipe(Path d)throws Exception{if(!Files.exists(d))return;try(var s=Files.walk(d)){for(Path p:s.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}}
  static boolean END;static net.minecraft.server.level.ServerLevel lv(net.minecraft.server.MinecraftServer s){return END?s.getLevel(net.minecraft.world.level.Level.END):s.overworld();}
  void find(){sv.runOnServer(s->{for(var e:lv(s).getAllEntities())if(e.entityTags().contains("mmu.root")){base[0]=e.blockPosition().getX();base[1]=e.blockPosition().getY();base[2]=e.blockPosition().getZ();}});}
  void use(){c.getInput().pressMouse(1);c.waitTicks(12);}
  void sneakUse(){c.getInput().holdShift();c.waitTicks(4);c.getInput().pressMouse(1);c.waitTicks(4);c.getInput().releaseShift();c.waitTicks(10);}
  void face(int r,float pitch){cmd("execute as @a at @s run rotate @s "+YAW[r]+" "+pitch);c.waitTicks(3);}
  double[] pt(int r,double x,double y,double z){double a=x-CX,X,Z;switch(r){case 0->{X=a;Z=z;}case 1->{X=-z;Z=a;}case 2->{X=-a;Z=-z;}default->{X=z;Z=-a;}}return new double[]{base[0]+.5+X,base[1]+y,base[2]+.5+Z};}
  void shot(String n,double x,double y,double z,double tx,double ty,double tz,int fov,int wait){
    double[] p=pt(0,x,y,z),q=pt(0,tx,ty,tz);c.runOnClient(m->m.options.fov().set(fov));
    cmd(String.format(Locale.ROOT,"execute anchored eyes run tp @a %.2f %.2f %.2f facing %.2f %.2f %.2f",p[0],p[1],p[2],q[0],q[1],q[2]));
    c.waitTicks(wait);int k=0;while(k<300&&!c.computeOnClient(m->m.levelRenderer.hasRenderedAllSections())){c.waitTicks(5);k+=5;}
    c.getInput().pressKey(290);c.waitTicks(2);c.takeScreenshot(n);c.getInput().pressKey(290);}
  int[] verify(int r,boolean gone)throws Exception{
    var dir=Path.of(System.getProperty("mmu.dir"));var pal=Files.readAllLines(dir.resolve("exp.pal"));ByteBuffer g=ByteBuffer.wrap(Files.readAllBytes(dir.resolve("exp.bin"))).order(ByteOrder.LITTLE_ENDIAN);
    return sv.computeOnServer(s->{var lv=lv(s);var R=new Rotation[]{Rotation.NONE,Rotation.CLOCKWISE_90,Rotation.CLOCKWISE_180,Rotation.COUNTERCLOCKWISE_90}[r];
      List<BlockState> st=new ArrayList<>();for(String p:pal)st.add(p.equals("air")?null:BlockStateParser.parseForBlock(BuiltInRegistries.BLOCK,p,false).blockState().rotate(R));
      int bad=0,n=0;Map<String,Integer> why=new TreeMap<>();var m=new BlockPos.MutableBlockPos();
      for(int x=0;x<L;x++)for(int y=0;y<H;y++)for(int z=0;z<W;z++){int i=g.getShort(2*((x*H+y)*W+z));int[] q=rot(r,x-CX,z-C);m.set(base[0]+q[0],base[1]+y,base[2]+q[1]);var a=lv.getBlockState(m);var e=gone?null:st.get(i);
        if(e==null){if(!a.isAir()){bad++;why.merge("extra "+a,1,Integer::sum);}}else{n++;if(a!=e){bad++;why.merge(e+" -> "+a,1,Integer::sum);}}}
      why.entrySet().stream().sorted((a,b)->b.getValue()-a.getValue()).limit(12).forEach(e->log("  diff "+e));return new int[]{n,bad};});}
  void build(int r){long t=System.nanoTime();int k=0;while(count("mmu.ship")==0&&k<1500){c.waitTicks(5);k+=5;}
    check(count("mmu.ship")==1,"dir "+r+" ship finished after "+k+" ticks, "+(System.nanoTime()-t)/1000000+" ms");}
  int forced(){return sv.computeOnServer(s->lv(s).getForceLoadedChunks().size());}
  @Override public void runTest(ClientGameTestContext ctx){try{run(ctx);}catch(Exception e){throw new RuntimeException(e);}}
  int dir=0;boolean soft=false;int fails=0;
  void ck(boolean b,String m){if(b)log("OK "+m);else{log("FAILED "+m);fails++;}}
  double py(){return sv.computeOnServer(s->w.getConnection().getServerPlayer().getY());}
  float hp(){return sv.computeOnServer(s->w.getConnection().getServerPlayer().getHealth());}
  boolean riding(){return sv.computeOnServer(s->w.getConnection().getServerPlayer().isPassenger());}
  void waitScan(){int k=0;while(score("#state","mmu.v")!=1&&k<1300){c.waitTicks(5);k+=5;}log("scan "+k+" ticks, base y "+score("#by","mmu.v")+" forced "+forced());c.waitTicks(10);}
  /** @(x,y,z) in a command becomes the world position of that ship coordinate */
  String sub(String t){var m=java.util.regex.Pattern.compile("@\\(([-\\d.]+),([-\\d.]+),([-\\d.]+)\\)").matcher(t);var b=new StringBuilder();while(m.find()){double[] p=pt(dir,Double.parseDouble(m.group(1)),Double.parseDouble(m.group(2)),Double.parseDouble(m.group(3)));m.appendReplacement(b,String.format(Locale.ROOT,"%.3f %.3f %.3f",p[0],p[1],p[2]));}m.appendTail(b);
    // @[x,y,z]: the same as whole block coordinates (blockpos arguments)
    var m2=java.util.regex.Pattern.compile("@\\[(-?\\d+),(-?\\d+),(-?\\d+)\\]").matcher(b.toString());var b2=new StringBuilder();while(m2.find()){double[] p=pt(dir,Integer.parseInt(m2.group(1)),Integer.parseInt(m2.group(2)),Integer.parseInt(m2.group(3)));m2.appendReplacement(b2,String.format(Locale.ROOT,"%d %d %d",(int)Math.floor(p[0]),(int)Math.floor(p[1]),(int)Math.floor(p[2])));}m2.appendTail(b2);return b2.toString();}
  int state(int lift){return sv.computeOnServer(s->{var b=s.getScoreboard();for(var e:lv(s).getAllEntities())if(e.entityTags().contains("mmu.lc"+lift)){var i=b.getPlayerScoreInfo(e,b.getObjective("mmu.st"));return i==null?-1:i.value();}return -2;});}
  void look(double x,double y,double z,double tx,double ty,double tz){double[] p=pt(dir,x,y,z),q=pt(dir,tx,ty,tz);cmd(String.format(Locale.ROOT,"execute anchored eyes run tp @a %.3f %.3f %.3f facing %.3f %.3f %.3f",p[0],p[1],p[2],q[0],q[1],q[2]));}
  void click(){c.waitTicks(4);c.getInput().pressMouse(1);c.waitTicks(2);}
  /** world height of the ground under the platform and at the north and south call post */
  double gPlat=-60;final double[] gPost={-60,-60};
  static final double[] FLOOR={23,32,41,50,61,75};
  /** lift no., stop where the player is, wanted stop: walks up to the panel, aims at the row, right-clicks, waits */
  void ride(int lift,int fr,int to,String how)throws Exception{if(lift==1&&fr==0){groundRide(to,how);return;}
    double f=lift==1?FLOOR[fr]:lift==2?FLOOR[fr-1]:FLOOR[fr+3],t=lift==1?(to==0?-1:FLOOR[to]):lift==2?FLOOR[to-1]:FLOOR[to+3];
    double gy=gPlat-base[1];double yb=f;double row=yb+.32+.36*(lift==1?to:to-1)+.18;
    double lx=lift==1?112:lift==2?92:183.4,lz=lift==1?9.44:lift==2?7.44:0;
    if(lift==3)look(181.6,yb,0,lx,row,lz);else look(lx+.3,yb,lz-2.1,lx+.3,row,lz);
    c.waitTicks(6);if(how.contains("shot"))c.takeScreenshot("ride_panel_"+lift+"_"+fr);click();int st=state(lift);ck(st>=1,"lift "+lift+" "+fr+"->"+to+" starts (state "+st+")");
    float h0=hp();int k=0;double hi=-999,lo=999;boolean rode=false;int fell=0;
    if(how.contains("sneak")){c.waitTicks(20);c.getInput().holdShift();}
    if(how.contains("relog")){c.waitTicks(30);log("before logout "+pos());rode=riding();relog();log("after login "+pos()+" lift state "+state(lift));}
    while(k<900&&state(lift)!=0){c.waitTick();k++;if(riding())rode=true;if(how.contains("shot")&&k%14==0)c.takeScreenshot("ride_"+lift+"_"+fr+to+"_"+k);}
    if(how.contains("sneak"))c.getInput().releaseShift();
    c.waitTicks(25);double y=py()-base[1],want=to==0&&lift==1?gy:t;
    ck(Math.abs(y-want)<.2&&!riding()&&rode,"lift "+lift+" "+fr+"->"+to+" in "+k+" ticks, y "+String.format("%.2f",y)+" want "+want+", rode "+rode+", riding "+riding());ck(hp()>=h0,"no damage "+h0+" -> "+hp());}
  double[] xyz(){return sv.computeOnServer(s->{var p=w.getConnection().getServerPlayer();return new double[]{p.getX(),p.getY(),p.getZ()};});}
  static double dist(double[] a,double[] b){return Math.sqrt(Math.pow(a[0]-b[0],2)+Math.pow(a[1]-b[1],2)+Math.pow(a[2]-b[2],2));}
  /** in front of the north (0) or south (1) call post, outside the light: right-click the row of a stop */
  void post(int side,int to,String shot){double f=gPost[side]-base[1],y=f+.62+.36*(to-1)+.18;if(side==0)look(108.3,f,.1,108.3,y,2.3);else look(115.7,f,12.9,115.7,y,10.7);c.waitTicks(6);if(!shot.isEmpty())c.takeScreenshot(shot);click();}
  /** on the platform that is down, in front of its stand */
  void stand(int to,String shot){double f=gPlat-base[1];look(112.3,f,7.3,112.3,f+.12+.32+.36*to+.18,9.44);c.waitTicks(6);if(!shot.isEmpty())c.takeScreenshot(shot);click();}
  /** real walking: turn to the point and hold the forward key until it is reached */
  int walkTo(double x,double z,int max){double[] q=pt(dir,x,0,z);cmd(String.format(Locale.ROOT,"execute as @a at @s anchored eyes facing %.3f ~ %.3f run rotate @s ~ 0",q[0],q[2]));c.waitTicks(3);c.getInput().holdKey(o->o.keyUp);int k=0;while(k<max){c.waitTick();k++;double[] p=xyz();if(Math.hypot(p[0]-q[0],p[2]-q[2])<.4)break;}c.getInput().releaseKey(o->o.keyUp);c.waitTicks(3);return k<max?k:-1;}
  String bar(){return c.computeOnClient(m->{try{var f=net.minecraft.client.gui.Hud.class.getDeclaredField("overlayMessageString");f.setAccessible(true);var t=(net.minecraft.network.chat.Component)f.get(m.gui.hud);return t==null?"":t.getString();}catch(Exception e){return e.toString();}});}
  /** blocks shown by all display entities with a tag */
  String lamps(String t){return sv.computeOnServer(s->{var q=new TreeMap<String,Integer>();for(var e:lv(s).getAllEntities())if(e.entityTags().contains(t)&&e instanceof net.minecraft.world.entity.Display.BlockDisplay b)q.merge(BuiltInRegistries.BLOCK.getKey(b.getBlockState().getBlock()).getPath(),1,Integer::sum);return q.toString();});}
  boolean green(){return lamps("mmu.ring").equals("{lime_concrete=4}")&&lamps("mmu.beam").equals("{lime_stained_glass=4}")&&count("mmu.gs")>30;}
  boolean yellow(){return lamps("mmu.ring").equals("{yellow_concrete=4}")&&lamps("mmu.beam").equals("{yellow_stained_glass=4}")&&count("mmu.gs")==0;}
  /** the platform comes down: whoever stands below, inside or outside the light, is neither moved nor seated */
  void coming(){double[] p0=xyz();double y0=p0[1],off=0;float h=hp();int k=0,rode=0;boolean light=yellow();String b="";while(state(1)!=3&&k<600){c.waitTick();k++;if(riding())rode++;off=Math.max(off,dist(p0,xyz()));if(k==40)b=bar();}
    ck(state(1)==3&&light&&green(),"platform is down after "+k+" ticks, light yellow before and green now");ck(rode==0&&off<.05,"player was not touched while it came down (moved "+String.format("%.2f",off)+")");ck(hp()>=h,"no damage");ck(b.contains("내려오는 중"),"message: "+b);}
  void waits(int n){int k=0;while(k<n&&state(1)==3&&!riding()){c.waitTick();k++;}ck(k==n,"waits for somebody to step on ("+k+" ticks), message: "+bar());}
  /** after stepping on: counts down, leaves, arrives */
  void leaves(int to,int most){int k=0;while(state(1)==3&&k<most){c.waitTick();k++;}String b=bar();ck(state(1)==1&&yellow(),"leaves "+k+" ticks after stepping on, message: "+b);arrive(to);}
  void arrive(int to){float h=hp();int k=0;boolean rode=false;while(k<900&&state(1)!=0){c.waitTick();k++;if(riding())rode=true;}c.waitTicks(25);double y=py()-base[1],want=to==0?gPlat-base[1]:FLOOR[to];
    ck(Math.abs(y-want)<.2&&rode&&!riding(),"arrives at stop "+to+" in "+k+" ticks, y "+String.format("%.2f",y)+" want "+want+", rode "+rode);ck(hp()>=h,"no damage "+h+" -> "+hp());}
  /** the whole way up from the ground; how: south = other call post, tp = do not walk (rough ground), stand = press on the platform that is down already */
  void groundRide(int to,String how){
    if(how.contains("stand")){ck(state(1)==0&&green(),"platform is down and idle");stand(to,"");ck(state(1)==3||state(1)==1,"stand answers (state "+state(1)+")");leaves(to,20);return;}
    int side=how.contains("south")?1:0;boolean there=green();post(side,to,"");
    if(there)ck(state(1)==3,"platform is down already, state "+state(1));else{ck(state(1)==1,"called from outside, state "+state(1));coming();}
    waits(40);
    if(how.contains("tp")){double[] p=pt(dir,111,gPlat-base[1],6.5);cmd(String.format(Locale.ROOT,"tp @a %.3f %.3f %.3f",p[0],p[1],p[2]));}
    else{int a=walkTo(side==0?110.7:113.3,side==0?1.9:11.1,80),b=walkTo(112,6.5,80);ck(a>0&&b>0,"walked onto the platform in "+(a+b)+" ticks");}
    if(how.contains("shot"))c.takeScreenshot("ground_countdown");leaves(to,90);}
  void run(ClientGameTestContext ctx)throws Exception{c=ctx;String mode=System.getProperty("mmu.mode");if(mode.equals("world")||mode.equals("states"))return;boolean sh=mode.startsWith("shot");
    var lines=Files.readAllLines(Path.of(System.getProperty("mmu.dir"),"tests",mode+".txt"));String first=lines.getFirst().startsWith("pack ")?lines.removeFirst().substring(5):"mmu_ship_datapack.zip";
    c.getInput().resizeWindow(sh?1600:640,sh?900:360);
    w=c.worldBuilder().create();try{sv=w.getServer();
      c.runOnClient(m->{m.options.renderDistance().set(sh?20:5);m.options.pauseOnLostFocus=false;m.options.guiScale().set(2);m.options.gamma().set(sh?1.0:0.5);m.options.inactivityFpsLimit().set(net.minecraft.client.InactivityFpsLimit.MINIMIZED);m.options.broadcastOptions();});
      sv.runOnServer(s->s.getPlayerList().setViewDistance(sh?20:5));pack(first);
      cmd("gamemode creative @a");cmd("gamerule advance_time false");cmd("time set 6000");
      for(String l:lines){l=l.strip();if(l.isEmpty()||l.startsWith("#"))continue;step(l);}
      check(fails==0,"ALL STEPS "+mode+" ("+fails+" failures)");
    }finally{w.close();}}
  void relog(){var save=w.getWorldSave();w.close();c.waitTicks(20);w=save.open();sv=w.getServer();sv.runOnServer(s->s.getPlayerList().setViewDistance(5));c.waitTicks(20);}
  void pack(String name)throws Exception{
      sv.runOnServer(s->{Path d=s.getWorldPath(net.minecraft.world.level.storage.LevelResource.DATAPACK_DIR);Files.createDirectories(d);Files.copy(Path.of(System.getProperty("mmu.dir"),name),d.resolve(name),StandardCopyOption.REPLACE_EXISTING);
        var pr=s.getPackRepository();pr.reload();var ids=new ArrayList<>(pr.getSelectedIds());ids.removeIf(i->i.startsWith("file/"));ids.add("file/"+name);s.reloadResources(ids);});
      c.waitTicks(60);
      int nf=sv.computeOnServer(s->{int n=0;for(var f:s.getFunctions().getFunctionNames())if(f.getNamespace().equals("mmu"))n++;return n;});
      long want;try(var z=new java.util.zip.ZipFile(System.getProperty("mmu.dir")+"/"+name)){want=z.stream().filter(e->e.getName().endsWith(".mcfunction")).count();}
      ck(nf==want,name+": all functions parsed: "+nf+"/"+want);}
  static String textOf(net.minecraft.world.entity.Entity d){try{for(var q:net.minecraft.world.entity.Display.TextDisplay.class.getDeclaredMethods())if(q.getReturnType()==net.minecraft.network.chat.Component.class&&q.getParameterCount()==0){q.setAccessible(true);return ((net.minecraft.network.chat.Component)q.invoke(d)).getString().replace("\n"," | ");}}catch(Exception z){return z.toString();}return "?";}
  String text(String t){return sv.computeOnServer(s->{String r="none";for(var e:lv(s).getAllEntities())if(e.entityTags().contains(t)&&e instanceof net.minecraft.world.entity.Display.TextDisplay)r=textOf(e);return r;});}
  String enty(String t){return sv.computeOnServer(s->{var b=new StringBuilder();for(var e:lv(s).getAllEntities())if(e.entityTags().contains(t))b.append(String.format(Locale.ROOT,"%s %.2f%s; ",e.getType().toShortString(),e.getY()-base[1],e.isPassenger()?" riding":""));return b.toString();});}
  /** ship coordinates of everything that carries the tag */
  String where(String t){int r=dir;return sv.computeOnServer(s->{var b=new StringBuilder();for(var e:lv(s).getAllEntities())if(e.entityTags().contains(t)){double X=e.getX()-base[0]-.5,Z=e.getZ()-base[2]-.5;double a,z;switch(r){case 0->{a=X;z=Z;}case 1->{z=-X;a=Z;}case 2->{a=-X;z=-Z;}default->{z=X;a=-Z;}}b.append(String.format(Locale.ROOT,"(%.1f %.1f %.1f) ",a+CX,e.getY()-base[1],z));}return b.toString();});}
  String pos(){return sv.computeOnServer(s->{var p=w.getConnection().getServerPlayer();return String.format(Locale.ROOT,"%.2f %.2f %.2f rel y %.2f riding %s health %.1f",p.getX(),p.getY(),p.getZ(),p.getY()-base[1],p.isPassenger(),p.getHealth());});}
  String blk(double[] p){return sv.computeOnServer(s->lv(s).getBlockState(BlockPos.containing(p[0],p[1],p[2])).toString());}
  double mspt(){return sv.computeOnServer(s->s.getAverageTickTimeNanos()/1e6);}
  void step(String l)throws Exception{String[] a=l.split("\\s+",2);String[] v=a.length>1?a[1].split("\\s+"):new String[0];double[] n=new double[v.length];for(int i=0;i<v.length;i++)try{n[i]=Double.parseDouble(v[i]);}catch(NumberFormatException e){n[i]=0;}
    switch(a[0]){
      case "cmd"->cmd(sub(a[1]));
      case "wait"->c.waitTicks((int)n[0]);
      case "pack"->pack(v[0]);
      case "build"->{dir=(int)n[0];if(END){cmd("execute in minecraft:the_end run tp @a 3.5 100 2.5");c.waitTicks(200);cmd("execute in minecraft:the_end run kill @e[type=minecraft:ender_dragon]");c.waitTicks(260);log("in the End at "+pos());}else cmd("tp @a 3.5 -60 2.5");c.waitTicks(15);cmd("clear @a");cmd("execute as @a at @s run function mmu:give");c.waitTicks(5);c.runOnClient(m->m.player.getInventory().setSelectedSlot(0));c.waitTicks(3);face(dir,0);use();waitScan();find();
        if(v.length>1){cmd("execute as @a at @s run rotate @s "+YAW[dir]+" -45");c.waitTicks(20);c.takeScreenshot("00_holo");face(dir,0);}
        use();build(dir);c.waitTicks(40);log("entities: parts "+count("mmu.part")+" doors "+count("mmu.door")+" buttons "+count("mmu.btn")+" screens "+count("mmu.scr")+" new "+count("mmu.new"));}
      case "find"->find();
      case "openworld"->{var save=w.getWorldSave();w.close();c.waitTicks(20);Path d=save.getSaveDirectory();log("save dir "+d);wipe(d);copy(Path.of(System.getProperty("mmu.dir"),v[0]),d);w=save.open();sv=w.getServer();log("opened "+v[0]+": "+pos());}
      case "dir"->dir=(int)n[0];
      case "end"->END=true;
      case "snapnow"->c.takeScreenshot(v[0]);
      case "tags"->log("player tags "+sv.computeOnServer(s->w.getConnection().getServerPlayer().entityTags().toString()+" held "+w.getConnection().getServerPlayer().getMainHandItem().getHoverName().getString()));
      case "relog"->{relog();log("after login "+pos());}
      case "ground"->{gPlat=n[0];gPost[0]=n[1];gPost[1]=n.length>2?n[2]:n[1];}
      case "post"->post(v[0].equals("s")?1:0,(int)n[1],v.length>2?v[2]:"");
      case "heights"->{int[] h=sv.computeOnServer(s->{var b=s.getScoreboard();int[] r=new int[3];for(var e:lv(s).getAllEntities())if(e.entityTags().contains("mmu.lc1")){int i=0;for(String o:new String[]{"mmu.gb","mmu.p0","mmu.p1"}){var q=b.getPlayerScoreInfo(e,b.getObjective(o));r[i++]=q==null?-999:q.value();}}return r;});gPlat=base[1]+h[0];gPost[0]=base[1]+h[1];gPost[1]=base[1]+h[2];log("ground under the platform "+gPlat+", call posts "+gPost[0]+" "+gPost[1]);}
      case "stand"->stand((int)n[0],v.length>1?v[1]:"");
      case "walkto"->{int k=walkTo(n[0],n[1],v.length>2?(int)n[2]:100);ck(k>0,"walked to "+v[0]+" "+v[1]+" in "+k+" ticks");}
      case "coming"->coming();
      case "waits"->waits((int)n[0]);
      case "leaves"->leaves((int)n[0],v.length>1?(int)n[1]:90);
      case "arrive"->arrive((int)n[0]);
      case "isstate"->ck(state((int)n[0])==(int)n[1],"lift "+v[0]+" state "+state((int)n[0])+" want "+v[1]);
      case "tostate"->{int k=0;while(state((int)n[0])!=(int)n[1]&&k<n[2]){c.waitTick();k++;}ck(state((int)n[0])==(int)n[1],"lift "+v[0]+" state "+v[1]+" after "+k+" ticks");}
      case "green"->ck(green(),"light is green, stand is up: "+lamps("mmu.ring")+lamps("mmu.beam")+count("mmu.gs"));
      case "yellow"->ck(yellow(),"light is yellow, no stand: "+lamps("mmu.ring")+lamps("mmu.beam")+count("mmu.gs"));
      case "bar"->{String b=bar();ck(b.contains(a[1]),"message \""+b+"\" has \""+a[1]+"\"");}
      case "state"->log("lift state "+state((int)n[0]));
      case "verify"->{int[] r=verify(dir,false);ck(r[1]==0,"dir "+dir+" blocks "+r[0]+" mismatches "+r[1]);}
      case "gone"->{int[] r=verify(dir,true);ck(r[1]==0,"footprint is empty, leftovers "+r[1]);ck(count("mmu.part")==0&&count("mmu.root")==0,"no entities left: "+count("mmu.part")+" "+count("mmu.root"));}
      case "remove"->{cmd(END?"execute in minecraft:the_end run tp @a 3.5 100 2.5":"tp @a 3.5 -60 2.5");c.waitTicks(10);cmd("clear @a");cmd("execute as @a at @s run function mmu:give");c.waitTicks(5);c.runOnClient(m->m.player.getInventory().setSelectedSlot(0));c.waitTicks(5);sneakUse();ck(count("mmu.ship")==1,"first sneak-use only asks");sneakUse();int k=0;while(count("mmu.root")>0&&k<1500){c.waitTicks(5);k+=5;}log("removed in "+k+" ticks");}
      case "forced"->ck(forced()==(int)n[0],"forced chunks "+forced());
      case "look"->{look(n[0],n[1],n[2],n[3],n[4],n[5]);c.waitTicks(5);}
      case "click"->click();
      case "ride"->ride((int)n[0],(int)n[1],(int)n[2],v.length>3?v[3]:"");
      case "walk"->{c.getInput().holdKeyFor(o->o.keyUp,(int)n[0]);}
      case "shot"->shot(v[0],n[1],n[2],n[3],n[4],n[5],n[6],v.length>7?(int)n[7]:80,v.length>8?(int)n[8]:12);
      case "snap"->{c.getInput().pressKey(290);c.waitTicks(1);c.takeScreenshot(v[0]);c.getInput().pressKey(290);}
      case "fov"->c.runOnClient(m->m.options.fov().set((int)n[0]));
      case "count"->{int k=count(v[0]);String op=v.length>1?v[1]:"";int q=v.length>2?(int)n[2]:0;boolean ok=op.isEmpty()||(op.equals("=")?k==q:op.equals(">")?k>q:k<q);if(op.isEmpty())log("count "+v[0]+" "+k);else ck(ok,"count "+v[0]+" "+k+" "+op+" "+q);}
      case "score"->log("score "+a[1]+" = "+score(v[0],v[1]));
      case "isscore"->ck(score(v[0],v[1])==(int)n[2],"score "+a[1]+" is "+score(v[0],v[1]));
      case "y"->ck(Math.abs(py()-base[1]-n[0])<(v.length>1?n[1]:.3),"player y "+String.format("%.2f",py()-base[1])+" want "+n[0]);
      case "pos"->log("player "+pos());
      case "enty"->log("y of "+v[0]+": "+enty(v[0]));
      case "until"->{int k=0;while(count(v[0])!=(int)n[1]&&k<n[2]){c.waitTicks(5);k+=5;}ck(count(v[0])==(int)n[1],"count "+v[0]+" is "+count(v[0])+" after "+k+" ticks");}
      case "where"->log("where "+v[0]+": "+where(v[0]));
      case "text"->log("text "+v[0]+": "+text(v[0]));
      case "fps"->{c.runOnClient(m->{m.options.enableVsync().set(false);m.options.framerateLimit().set(260);});look(n[1],n[2],n[3],n[4],n[5],n[6]);c.waitTicks(30);int k=0;while(k<300&&!c.computeOnClient(m->m.levelRenderer.hasRenderedAllSections())){c.waitTicks(5);k+=5;}
        long t0=System.nanoTime();c.waitTicks(50);double sec=(System.nanoTime()-t0)/1e9;log(String.format(Locale.ROOT,"fps %s %d (50 ticks in %.1f s)",v[0],c.computeOnClient(m->m.getFps()),sec));}
      case "mspt"->log("server tick "+String.format("%.2f ms",mspt()));
      case "sneak"->{if(v[0].equals("on"))c.getInput().holdShift();else c.getInput().releaseShift();}
      case "block"->log("block "+a[1]+" = "+blk(pt(dir,n[0],n[1],n[2])));
      default->throw new IllegalStateException("unknown step "+l);}}
}
