package bv;
import org.openjdk.jmh.annotations.*;
import java.util.*;
@State(Scope.Thread) @BenchmarkMode(Mode.AverageTime) @OutputTimeUnit(java.util.concurrent.TimeUnit.NANOSECONDS)
public class Kernels {
  int[] base; int nstr; byte[] a, b;
  @Setup public void setup(){
    double s=Double.parseDouble(System.getProperty("bv.scale","1.0"));
    Random r=new Random(1); base=new int[(int)(10000*s+0.5)]; for(int i=0;i<base.length;i++)base[i]=r.nextInt();
    nstr=(int)(2000*s+0.5); a=new byte[(int)((1<<20)*s+0.5)]; b=new byte[a.length]; Arrays.fill(a,(byte)1);
  }
  @Benchmark public int[] k2_sort(){ int[] c=base.clone(); Arrays.sort(c); return c; }
  @Benchmark public String k4_string(){ StringBuilder sb=new StringBuilder(); for(int i=0;i<nstr;i++){ sb.append(i).append(','); } return sb.toString(); }
  @Benchmark public byte[] k5_memcpy(){ System.arraycopy(a,0,b,0,a.length); return b; }
}
