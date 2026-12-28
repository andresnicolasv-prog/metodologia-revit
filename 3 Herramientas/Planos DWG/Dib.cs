using System;using System.IO;using System.Text;using System.Drawing;using System.Drawing.Imaging;using System.Collections.Generic;using System.Globalization;
public class Dib{ static CultureInfo ci=CultureInfo.InvariantCulture; public static List<string[]> R=new List<string[]>();
 public static void Cargar(string f){R.Clear();foreach(var l in File.ReadLines(f,Encoding.Default)){R.Add(l.Split('|'));}}
 static double[] P(string s){try{var a=s.Split(',');return new[]{double.Parse(a[0],ci),double.Parse(a[1],ci)};}catch{return null;}}
 public static void Ver(double x1,double y1,double x2,double y2,int ancho,string o,float fs){double e=ancho/(x2-x1);int alto=(int)((y2-y1)*e);
  using(var b=new Bitmap(ancho,alto))using(var g=Graphics.FromImage(b)){g.Clear(Color.White);var fo=new Font("Arial",fs);
  foreach(var q in R){if(q.Length<3)continue; if(q[0]=="L"){var a=P(q[1]);var c=P(q[2]);if(a==null||c==null)continue;if(Math.Max(a[0],c[0])<x1||Math.Min(a[0],c[0])>x2||Math.Max(a[1],c[1])<y1||Math.Min(a[1],c[1])>y2)continue;
    g.DrawLine(Pens.Black,(float)((a[0]-x1)*e),(float)((y2-a[1])*e),(float)((c[0]-x1)*e),(float)((y2-c[1])*e));}
   else if(q[0]=="T"){var a=P(q[1]);if(a==null||a[0]<x1||a[0]>x2||a[1]<y1||a[1]>y2)continue;g.DrawString(q[2],fo,Brushes.Blue,(float)((a[0]-x1)*e),(float)((y2-a[1])*e));}}
  b.Save(o,ImageFormat.Png);}}
 public static string Tipos(){var t=new SortedDictionary<string,int>();foreach(var q in R){int n;t.TryGetValue(q[0],out n);t[q[0]]=n+1;}var s="";foreach(var k in t)s+=k.Key+"="+k.Value+" ";return s;}
 public static string Capas(double x1,double y1,double x2,double y2){var t=new SortedDictionary<string,int>();foreach(var q in R){if(q[0]!="L"||q.Length<4)continue;var a=P(q[1]);if(a==null||a[0]<x1||a[0]>x2||a[1]<y1||a[1]>y2)continue;int n;t.TryGetValue(q[3],out n);t[q[3]]=n+1;}var s="";foreach(var k in t)s+=k.Key+"="+k.Value+"; ";return s;}
}