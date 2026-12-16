import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, sys
out=sys.argv[1]
NAVY="#14213D";TEAL="#1F7A8C";ORANGE="#E8A23A";GRAY="#8A94A6";BODY="#4A5568";CREAM="#F5F3EE"
plt.rcParams.update({"font.family":"Arial","font.size":15,"text.color":BODY})
def chart(fn,cats,series,ylim):
    fig,ax=plt.subplots(figsize=(7.4,4.1),dpi=220); fig.patch.set_facecolor(CREAM); ax.set_facecolor(CREAM)
    x=np.arange(len(cats)); n=len(series); w=0.8/n
    for i,(name,vals,col) in enumerate(series):
        b=ax.bar(x+(i-(n-1)/2)*w,vals,w*0.92,color=col,label=name)
        for r,v in zip(b,vals): ax.text(r.get_x()+r.get_width()/2,v+0.4,f"{v:.1f}",ha="center",va="bottom",fontsize=13,color=NAVY,fontweight="bold")
    ax.set_xticks(x,cats,fontsize=14,color=BODY); ax.set_ylim(*ylim); ax.set_yticks([])
    for s in ("top","right","left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRAY); ax.tick_params(axis="x",length=0,pad=8)
    ax.legend(loc="upper left",frameon=False,ncol=n,fontsize=13,bbox_to_anchor=(0,1.1))
    fig.tight_layout(); fig.savefig(fn,facecolor=CREAM); plt.close(fig)
chart(out+"/rq4.png",["Tiger alone","Re-ranking\nonly","Augmentation\nonly","Full\nTypeCare"],
      [("Our rerun",[67.8,77.2,78.8,80.3],TEAL),("Paper (Table 7)",[67.8,76.7,75.5,78.1],ORANGE)],(60,85))
chart(out+"/rq3.png",["Top-1","Top-3","Top-5"],
      [("Error counting (TypeCare)",[80.3,85.9,87.5],TEAL),("Strict rejection",[75.8,79.1,79.3],GRAY)],(60,92))
