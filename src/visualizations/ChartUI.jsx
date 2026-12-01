export function MetricCard({label,value,detail,tone='cyan'}){return <article className={`viz-metric tone-${tone}`}><span>{label}</span><strong>{value}</strong>{detail&&<small>{detail}</small>}</article>;}

export function AnalysisCategoryTabs({categories,value,onChange}){return <div className="analysis-tabs" role="tablist" aria-label="Analysis categories">{categories.map(({id,label,icon:Icon})=><button key={id} type="button" role="tab" aria-selected={value===id} className={value===id?'active':''} onClick={()=>onChange(id)}>{Icon&&<Icon size={14}/>}<span>{label}</span></button>)}</div>;}
