"""Eight visual examples using SYNTHETIC data or conceptual geometry only.
Usage: python examples/gallery.py --out /tmp/engineering-demo --formats png,pdf,svg
"""
import argparse
from pathlib import Path
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patches, colors
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from figurekit import setup_style, make_figure, export_figure, BLUE, ORANGE, GREEN, GRAY, INK

def label(ax,letter,title):
    ax.set_title(f"({letter}) {title}",loc="left",fontweight="medium",pad=7)

def demo(fig, conceptual=False):
    fig.suptitle("CONCEPTUAL EXAMPLE · NOT TO SCALE" if conceptual else "SYNTHETIC EXAMPLE · NOT MEASURED",fontsize=7,color=GRAY,fontweight="medium")

def time_series():
    from figurekit import compact_grid, paper_axes, check_figure_notes, check_panel_separation
    from matplotlib.lines import Line2D
    f,rows,leg=compact_grid(170,row_heights_mm=(44,44),column_weights=(2.25,1),
        left_mm=13,right_mm=5,top_mm=3,bottom_mm=23,row_gap_mm=20,
        column_gap_mm=10,legend_mm=6,legend_gap_mm=3,dpi=200)
    series=[("Reference","#888D91","-",.65),("Model A","#387FAD","-",.8),
            ("Model B","#BD8259","--",.8)]
    for i,(main,detail) in enumerate(rows):
        period=(2.,1.4)[i]; t=np.linspace(0,24,2401)
        y=np.sin(2*np.pi*t/period)+.035*np.sin(9*t)
        v=.96*np.sin(2*np.pi*t/period+.09)
        w=.99*np.sin(2*np.pi*t/period+.02)
        start=12;end=start+4*period
        for ax in (main,detail):
            for (name,c,ls,lw),q in zip(series,(y,v,w)):
                ax.plot(t,q,label=name,color=c,ls=ls,lw=lw)
            paper_axes(ax)
            ax.set(ylim=(-1.15,1.15),xlabel=r"$t$ (s)")
        main.set(xlim=(0,24),ylabel=r"$u$ (a.u.)")
        pos=detail.get_position()
        detail.set_position([pos.x0,pos.y0+.09*pos.height,pos.width,.82*pos.height])
        detail.set(xlim=(start,end))
        main.axvspan(start,end,facecolor="#A1A6AA",alpha=.10,zorder=0)
        for x in (start,end):main.axvline(x,color="#C76565",ls="--",lw=.7)
        for sp in detail.spines.values():sp.set_color("#C76565");sp.set_linestyle("--")
    leg.legend(handles=rows[0][0].lines[:3]+[patches.Patch(facecolor="#E8E8E8",edgecolor="#C76565",linestyle="--",label="Selected window")],
        loc="center",ncol=4,frameon=False,fontsize=7.5,handlelength=1.7)
    f.canvas.draw();ren=f.canvas.get_renderer()
    for i,row in enumerate(rows):
        y=min(a.xaxis.label.get_window_extent(ren).y0 for a in row)
        x=(row[0].bbox.x0+row[1].bbox.x1)/2
        xx,yy=f.transFigure.inverted().transform((x,y-2.5*f.dpi/25.4))
        f.text(xx,yy,rf"({chr(97+i)}) $T$ = {(2.,1.4)[i]:.1f} s",ha="center",va="top",fontsize=8.5)
    f.text(.5,2.5/(f.get_size_inches()[1]*25.4),"Synthetic",ha="center",va="bottom",fontsize=7)
    issues=check_figure_notes(f)+check_panel_separation(f,pairs=[(a,b,"horizontal") for a,b in rows]+[(rows[0][j],rows[1][j],"vertical") for j in range(2)])
    if issues:raise RuntimeError("; ".join(issues))
    return f

def model_validation():
    fig=make_figure(170,77);a,b=fig.subplots(1,2)
    rng=np.random.default_rng(18);x=np.linspace(5,95,62);y=x+rng.normal(0,3,len(x));err=y-x
    a.fill_between([0,105],[0,89.25],[0,120.75],color=BLUE,alpha=.09,label="Illustrative ±15% criterion")
    a.plot([0,105],[0,105],ls="--",color=GRAY,lw=.8)
    a.scatter(x,y,s=13,facecolor=BLUE,edgecolor="white",linewidth=.3)
    a.set(xlim=(0,105),ylim=(0,105),xlabel="Reference (a.u.)",ylabel="Model (a.u.)",aspect="equal")
    a.text(.04,.94,f"n = {len(x)}\nRMSE = {np.sqrt(np.mean(err**2)):.2f}",transform=a.transAxes,va="top",fontsize=8)
    a.legend(loc="lower right",fontsize=6.5)
    b.axhline(0,color=GRAY,ls="--");b.scatter(x,err,s=13,color=BLUE,alpha=.8);b.set(xlabel="Reference (a.u.)",ylabel="Model − reference (a.u.)",xlim=(0,105))
    label(a,"a","Agreement");label(b,"b","Residual structure");demo(fig);return fig

def paired_comparison():
    # Synthetic matched positive absolute percentage errors, not observations.
    from figurekit import compact_grid, paper_axes, check_figure_notes, check_panel_separation
    rng=np.random.default_rng(37)
    n=64
    common=rng.lognormal(1.4,.55,n)
    refs=np.maximum(0,common[:,None]+rng.normal([1.7,4.6,2.2,3.1],3.4,(n,4)))
    research=np.maximum(0,common+rng.normal(-.8,2.3,n))
    diff=refs-research[:,None]
    fig,rows,_=compact_grid(170,row_heights_mm=(49,),left_mm=15,right_mm=6,
                            column_gap_mm=15,top_mm=5,bottom_mm=20,legend_mm=0,dpi=200)
    a,b=rows[0]
    for ax in (a,b): paper_axes(ax)
    for j,name in enumerate(("A","B","C","D")):
        y=3-j
        d=diff[:,j]
        # Deterministic display jitter only; the original difference is unchanged.
        jitter=np.linspace(-.13,.13,n)[np.argsort(rng.random(n))]
        a.scatter(d,y+jitter,s=7,color="#A2ACB5",alpha=.55,linewidths=0)
        m,sd=d.mean(),d.std(ddof=1)
        a.errorbar(m,y,xerr=sd,fmt="D",ms=3.5,mfc="white",mec="#2878A0",
                   color="#2878A0",elinewidth=1.2,capsize=1.7,zorder=4)
    a.axvline(0,color="#9099A0",lw=.75,ls="--")
    a.set(yticks=[0,1,2,3],yticklabels=["D","C","B","A"],ylim=(-.5,3.5),
          xlabel=r"$\Delta$APE (pp)")
    lim=max(abs(diff.min()),abs(diff.max()),abs((diff.mean(0)-diff.std(0,ddof=1)).min()),abs((diff.mean(0)+diff.std(0,ddof=1)).max()))
    a.set_xlim(-np.ceil(lim),np.ceil(lim))
    a.set_title("Mean ± sample SD",loc="left",fontsize=8,pad=3)
    d=np.sort(diff[:,0]);x=np.arange(1,n+1)
    c=np.where(d>0,"#2878A0",np.where(d<0,"#BC8578","#9099A0"))
    b.axhline(0,color="#9099A0",lw=.75)
    b.vlines(x,0,d,color=c,lw=.65,alpha=.8)
    b.scatter(x,d,c=c,s=7,linewidths=0)
    b.set(xlim=(0,n+1),xlabel="Matched cases, sorted",ylabel=r"$\Delta$APE (pp)")
    b.set_title(f"A vs research · n = {n}",loc="left",fontsize=8,pad=3)
    fig.canvas.draw();ren=fig.canvas.get_renderer()
    for i,ax in enumerate((a,b)):
        bb=ax.xaxis.label.get_window_extent(ren)
        xx,yy=fig.transFigure.inverted().transform((ax.bbox.x0+ax.bbox.width/2,bb.y0-2*fig.dpi/25.4))
        fig.text(xx,yy,("(a) Matched differences","(b) Sorted improvement")[i],
                 ha="center",va="top",fontsize=8)
    fig.text(.5,2.5/(fig.get_size_inches()[1]*25.4),
             "Synthetic · positive: lower research-method error",ha="center",va="bottom",fontsize=7)
    issues=check_figure_notes(fig)+check_panel_separation(fig,pairs=[(a,b,"horizontal")])
    if issues:raise RuntimeError("; ".join(issues))
    return fig

def parameter_sensitivity():
    # Synthetic example only: six independent factors, ten matched replicates.
    from figurekit import compact_grid, paper_axes, check_figure_notes, check_panel_separation
    w=(170-13-5-9)/2
    fig,rows,legend_ax=compact_grid(170,row_heights_mm=(w/2.55,)*3,
        left_mm=13,right_mm=5,top_mm=3,bottom_mm=17,
        row_gap_mm=15,column_gap_mm=9,legend_mm=6,legend_gap_mm=3,dpi=200)
    rng=np.random.default_rng(72)
    x=np.linspace(0,1,5)
    roles=[("Overall","#2878A0","o"),("Front","#C43D3D","s"),
           ("Middle","#D58B31","D"),("Rear","#408C45","^")]
    for k,ax in enumerate(sum(rows,[])):
        centers=np.stack([1.02+.12*np.sin((k+1)*x/2),.91+.07*x,
                          .84+.09*np.cos((k+2)*x/3)],axis=-1)
        samples=centers[:,None,:]+rng.normal(0,.055,(len(x),10,3))
        values=np.concatenate([samples.mean(axis=2,keepdims=True),samples],axis=2)
        mu=values.mean(axis=1);sd=values.std(axis=1,ddof=1)
        for j,(_,col,_) in enumerate(roles):
            ax.fill_between(x,mu[:,j]-sd[:,j],mu[:,j]+sd[:,j],
                            color=col,alpha=.15,lw=0,zorder=1)
        handles=[]
        for j,(name,col,mark) in enumerate(roles):
            h,=ax.plot(x,mu[:,j],color=col,marker=mark,lw=1.0,ms=3,
                       mec="white",mew=.35,label=name,zorder=3 if j else 4)
            handles.append(h)
        paper_axes(ax)
        ax.set(xlabel=rf"$p_{{{k+1}}}$ (–)",ylabel="Response ratio" if k%2==0 else "",ylim=(.65,1.25),
               xticks=np.linspace(0,1,5),yticks=[.7,.9,1.1])
        ax.tick_params(labelsize=7.5)
    from matplotlib.lines import Line2D
    keys=[Line2D([],[],color=h.get_color(),marker=h.get_marker(),
                 markersize=h.get_markersize(),markeredgecolor=h.get_markeredgecolor(),
                 markeredgewidth=h.get_markeredgewidth(),linestyle="none")
          for h in handles]
    legend_ax.legend(handles=keys,labels=[q[0] for q in roles],loc="center",
                     ncol=4,frameon=False,fontsize=7.5,handlelength=.6,
                     handletextpad=.3,columnspacing=1.0)
    fig.canvas.draw()
    renderer=fig.canvas.get_renderer()
    for k,ax in enumerate(sum(rows,[])):
        bbox=ax.xaxis.label.get_window_extent(renderer)
        xfig,yfig=fig.transFigure.inverted().transform(
            ((ax.bbox.x0+ax.bbox.x1)/2,bbox.y0-1.5*fig.dpi/25.4))
        fig.text(xfig,yfig,rf"({chr(97+k)}) $p_{{{k+1}}}$",ha="center",va="top",fontsize=8)
    fig.text(.5,3/(fig.get_size_inches()[1]*25.4),"Synthetic · mean ± SD (n = 10)",
             ha="center",va="bottom",fontsize=7,color=GRAY)
    pairs=[(row[0],row[1],"horizontal") for row in rows]
    pairs += [(rows[i][j],rows[i+1][j],"vertical") for i in range(2) for j in range(2)]
    issues=check_figure_notes(fig)+check_panel_separation(fig,pairs=pairs)
    if issues:raise RuntimeError("; ".join(issues))
    return fig

def annotated_heatmap():
    fig=make_figure(170,73);a,b=fig.subplots(1,2)
    v=np.array([[7.4,9.2,12.1],[5.8,7.3,10.3],[4.7,6.4,np.nan],[8.2,8.4,11.9]])
    d=v[:,[0]]-v
    for ax,data,cmap,norm,title,unit in [
        (a,v,"Blues",colors.Normalize(0,14),"Absolute error","Error (%)"),
        (b,d,"RdBu",colors.TwoSlopeNorm(vmin=-8,vcenter=0,vmax=8),"Relative to method A","A − method (pp)")]:
        cm=plt.get_cmap(cmap).copy();cm.set_bad("#E9ECEF")
        im=ax.imshow(np.ma.masked_invalid(data),cmap=cm,norm=norm,aspect="auto")
        for i,j in np.ndindex(data.shape):
            val=data[i,j]
            if np.isnan(val): txt="—";col=GRAY
            else:
                txt=f"{val:.1f}";r,g,bb,_=im.cmap(im.norm(val));col="white" if .2126*r+.7152*g+.0722*bb<.46 else INK
            ax.text(j,i,txt,ha="center",va="center",color=col,fontsize=8)
        ax.set(xticks=range(3),xticklabels=["A","B","C"],yticks=range(4),yticklabels=["Case 1","Case 2","Case 3","Case 4"])
        fig.colorbar(im,ax=ax,shrink=.8,label=unit)
        label(ax,"a" if ax is a else "b",title)
    demo(fig);return fig

def engineering_schematic():
    fig=make_figure(170,81);a,b=fig.subplots(1,2)
    for ax in (a,b):ax.set_aspect("equal");ax.axis("off")
    a.set(xlim=(0,10),ylim=(0,6))
    a.add_patch(patches.Rectangle((.3,.5),9.4,4.8,facecolor="#E3EFF5",edgecolor="#94A9B7",lw=.8))
    for y in (1.6,2.9,4.2):
        a.annotate("",xy=(3,y),xytext=(.8,y),arrowprops=dict(arrowstyle="->",color=BLUE,lw=1.2))
    for i,x in enumerate((4.6,7.1),1):
        a.add_patch(patches.Circle((x,2.9),.53,fc="#AAB8C1",ec=INK,lw=.8));a.text(x,2.9,f"P{i}",ha="center",va="center")
    a.plot([4.6,7.1],[2.9,2.9],ls=":",lw=.6,color=GRAY)
    a.annotate("",xy=(7.1,1.3),xytext=(4.6,1.3),arrowprops=dict(arrowstyle="<->",color=INK,lw=.8));a.text(5.85,1.06,"S",ha="center")
    a.text(1.8,4.7,"Flow",color=BLUE,ha="center");label(a,"a","Plan")
    b.set(xlim=(0,10),ylim=(0,6));xx=np.linspace(.4,9.6,200);bed=1.6-.72*np.exp(-((xx-5.5)/1.3)**2)
    b.fill_between(xx,bed,4.7,color="#E3EFF5");b.fill_between(xx,.4,bed,color="#D9CEC1");b.plot(xx,bed,color="#82725F",lw=1)
    b.plot([.4,9.6],[4.7,4.7],color=BLUE,lw=1);b.add_patch(patches.Rectangle((4.95,.4),1,4.9,fc="#AAB8C1",ec=INK,lw=.8))
    b.plot([.4,9.6],[1.6,1.6],ls="--",lw=.6,color=GRAY);b.plot([5.5,7.15],[.88,.88],ls=":",lw=.6,color=GRAY);b.annotate("",xy=(7.15,1.6),xytext=(7.15,.88),arrowprops=dict(arrowstyle="<->",color=INK,lw=.8))
    b.text(7.35,1.25,"Scour depth",va="center",fontsize=7);b.text(.5,4.92,"Water surface",color=BLUE,fontsize=8)
    label(b,"b","Conceptual section");demo(fig,True);return fig

def research_workflow():
    # Conceptual dependencies, not a claim about an implemented project.
    from figurekit import check_text_layout
    f=plt.figure(figsize=(170/25.4,98/25.4),dpi=200)
    a=f.add_axes([.045,.07,.91,.89]);a.set(xlim=(0,150),ylim=(0,84));a.axis("off")
    nodes={};pairs=[]
    def stage(y,title):
        a.add_patch(patches.Rectangle((1,y),148,25,fc="white",ec="#426176",lw=.9))
        a.add_patch(patches.Rectangle((1,y+20),148,5,fc="#E7EDF4",ec="none"))
        a.text(4,y+22.5,title,ha="left",va="center",fontsize=9,color="#426176")
    def node(key,x,y,w,h,label,final=False,light=False):
        box=patches.Rectangle((x,y),w,h,fc="#45667E" if final else "#E7EDF4" if light else "white",ec="#426176",lw=.7)
        a.add_patch(box);txt=a.text(x+w/2,y+h/2,label,ha="center",va="center",fontsize=8,color="white" if final else "#30353A")
        nodes[key]=(x,y,w,h);pairs.append((txt,box))
    def arrow(p,q,ls="-"):
        a.annotate("",xy=q,xytext=p,arrowprops=dict(arrowstyle="-|>",lw=.8,color="#426176",linestyle=ls,shrinkA=0,shrinkB=0))
    stage(57,"I  Physical inputs and model")
    node("input",6,62,36,11,"Geometry / inflow")
    node("solve",56,62,38,11,"Hydraulic model")
    node("pred",108,62,36,11,"Predicted response",light=True)
    arrow((42,67.5),(56,67.5));arrow((94,67.5),(108,67.5))
    stage(29,"II  Independent verification")
    node("obs",6,34,36,11,"Reference data")
    node("cmp",56,34,38,11,"Matched comparison")
    node("err",108,34,36,11,"Error metrics",light=True)
    arrow((42,39.5),(56,39.5));arrow((94,39.5),(108,39.5))
    # Predicted response enters comparison via separate interstage connection.
    a.plot([126,126,75],[62,54,54],lw=.8,color="#426176")
    arrow((75,54),(75,45))
    stage(1,"III  Assessment")
    node("criteria",6,6,36,11,"Criteria")
    node("eval",56,6,38,11,"Evaluation")
    node("out",108,6,36,11,"Assessment",final=True)
    arrow((42,11.5),(56,11.5));arrow((94,11.5),(108,11.5))
    a.plot([126,126,75],[34,26,26],lw=.8,color="#426176")
    arrow((75,26),(75,17))
    f.text(.5,.015,"Conceptual workflow",ha="center",fontsize=7)
    f.canvas.draw();ren=f.canvas.get_renderer()
    for txt,box in pairs:
        b=box.get_window_extent(ren);q=txt.get_window_extent(ren);g=1.8*f.dpi/25.4
        assert b.x0+g<=q.x0 and q.x1<=b.x1-g and b.y0+g<=q.y0 and q.y1<=b.y1-g,txt.get_text()
    return f

def mechanism_schematic():
    # Conceptual vector projection and depth-integrated distributed loading.
    f=plt.figure(figsize=(170/25.4,78/25.4),dpi=200)
    a=f.add_axes([.045,.20,.43,.72]);b=f.add_axes([.52,.20,.435,.72])
    for ax in (a,b):ax.set_aspect("equal");ax.axis("off")
    a.set(xlim=(-.5,7),ylim=(-.7,5.3))
    origin=np.array([.8,1.0]);theta=np.deg2rad(35);v=4.2*np.array([np.cos(theta),np.sin(theta)]);p=origin+v
    def arr(ax,p,q,color="#5B91B8",lw=.9):
        ax.annotate("",xy=q,xytext=p,arrowprops=dict(arrowstyle="->",lw=lw,color=color,shrinkA=0,shrinkB=0))
    arr(a,origin,(6.5,1.0),"#646B70",.7);arr(a,origin,(.8,4.9),"#646B70",.7)
    arr(a,origin,p);a.plot([p[0],p[0]],[1,p[1]],ls="--",lw=.6,color="#8C9CA7")
    a.add_patch(patches.Arc(origin,1.5,1.5,theta1=0,theta2=35,ec="#879BA8",lw=.7))
    a.text(6.55,.9,r"$x$");a.text(.65,5.0,r"$y$");a.text(2.1,2.5,r"$U$",color="#5B91B8")
    a.text(1.55,1.23,r"$\alpha$");a.text(2.45,.67,r"$U_x$");a.text(p[0]+.18,2.0,r"$U_y$")
    a.text(3.4,-.25,r"$U_x=U\cos\alpha,\quad U_y=U\sin\alpha$",ha="center",fontsize=8.5)
    b.set(xlim=(0,7.5),ylim=(-.7,5.3))
    b.add_patch(patches.Rectangle((.4,1.0),6.5,3.1,fc="#DFEEF5",ec="none"))
    b.plot([.4,6.9],[4.1,4.1],color="#5B91B8",lw=.8)
    b.plot([.4,6.9],[1,1],color="#8B8A85",lw=.8)
    b.add_patch(patches.Rectangle((1.55,1),.62,3.7,fc="#D0DCE3",ec="#879BA8",lw=.8,zorder=3))
    b.add_patch(patches.Ellipse((1.86,4.7),.62,.15,fc="#D0DCE3",ec="#879BA8",lw=.7,zorder=4))
    for z in np.linspace(1.35,3.85,6):
        arr(b,(2.2,z),(2.2+(.55+.48*(z-1.0)),z),lw=.8)
    b.text(4.1,3.65,r"$f_x(z)$",color="#5B91B8");b.text(.45,4.25,r"$z=\eta$",fontsize=8)
    b.text(.45,.72,r"$z=-d$",fontsize=8)
    b.text(4.5,2.5,"Illustrative\nload profile",ha="center",fontsize=8,color="#68747D")
    b.text(3.6,-.22,r"$F_x=\int_{-d}^{\eta} f_x(z)\,\mathrm{d}z$",ha="center",fontsize=9)
    f.text(.26,.115,"(a) Velocity projection",ha="center",fontsize=8.5)
    f.text(.74,.115,"(b) Depth integration",ha="center",fontsize=8.5)
    f.text(.5,.025,"Conceptual · not to scale",ha="center",fontsize=7)
    return f

PLOTS={f.__name__:f for f in (time_series,model_validation,paired_comparison,parameter_sensitivity,annotated_heatmap,engineering_schematic,research_workflow,mechanism_schematic)}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True);p.add_argument("--formats",default="png,pdf,svg");p.add_argument("--only",choices=tuple(PLOTS));p.add_argument("--dpi",type=int,default=300);p.add_argument("--overwrite",action="store_true")
    args=p.parse_args();fmt=args.formats.split(",")
    if not all(x in ("png","pdf","svg") for x in fmt):p.error("formats must be png,pdf,svg")
    print("Fonts:",setup_style())
    for name,fn in PLOTS.items():
        if args.only and args.only!=name:continue
        fig=fn()
        try:
            for ext in fmt:
                target=args.out/f"{name}.{ext}"
                result=export_figure(fig,target,dpi=args.dpi,overwrite=args.overwrite)
                print(target.name,result)
        finally:plt.close(fig)
if __name__=="__main__":main()

