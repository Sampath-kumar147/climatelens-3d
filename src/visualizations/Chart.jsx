import { lazy, Suspense, useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import { Download, Expand, RotateCcw, Shrink } from 'lucide-react';

const PlotlyChart=lazy(()=>import('./PlotlyChart.jsx'));

export const CHART_COLORS={ink:'#080d17',panel:'#101824',line:'rgba(148,163,184,.12)',grid:'rgba(148,163,184,.10)',text:'#f1f5f9',muted:'#94a3b8',cyan:'#67e8f9',blue:'#60a5fa',purple:'#a78bfa',orange:'#fb923c',coral:'#fb7185',green:'#34d399',yellow:'#fbbf24'};
const axis={automargin:true,showline:false,showgrid:true,gridcolor:CHART_COLORS.grid,gridwidth:1,zerolinecolor:'rgba(148,163,184,.16)',tickfont:{color:CHART_COLORS.muted,size:10},title:{font:{color:'#aeb9c8',size:11}},ticks:'',fixedrange:false};
const layoutBase={paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'rgba(0,0,0,0)',font:{family:'Manrope,Inter,system-ui,sans-serif',color:CHART_COLORS.muted,size:11},margin:{l:54,r:24,t:20,b:50},xaxis:{...axis,showgrid:false},yaxis:{...axis},legend:{orientation:'h',y:-.24,x:0,font:{color:'#b9c6d6',size:10},bgcolor:'rgba(0,0,0,0)'},hoverlabel:{bgcolor:'rgba(10,18,30,.96)',bordercolor:'rgba(148,163,184,.25)',font:{family:'Manrope,Inter,system-ui,sans-serif',color:CHART_COLORS.text,size:11}},hovermode:'closest',uirevision:'climatelens',transition:{duration:350,easing:'cubic-in-out'},showlegend:true};

function fmt(v){return Number.isFinite(v)?new Intl.NumberFormat('en',{maximumFractionDigits:2}).format(v):'—';}
function csvEscape(v){const s=String(v??'');return /[",\n]/.test(s)?`"${s.replaceAll('"','""')}"`:s;}
function chartInsight(data,layout){
 const points=[];
 for(const trace of data){
  if(Array.isArray(trace.y)&&Array.isArray(trace.x)&&!Array.isArray(trace.z))for(let i=0;i<Math.min(trace.x.length,trace.y.length);i++){const x=Number(trace.x[i]),y=Number(trace.y[i]);if(Number.isFinite(x)&&Number.isFinite(y))points.push({x,y,name:trace.name});}
 }
 if(points.length){const low=points.reduce((a,b)=>b.y<a.y?b:a),high=points.reduce((a,b)=>b.y>a.y?b:a),unit=typeof layout.yaxis?.title==='string'?layout.yaxis.title:(layout.yaxis?.title?.text||'');const suffix=unit?` ${unit.replace(/[()]/g,'')}`:'';if(points.length>1&&Number.isFinite(low.x)&&Number.isFinite(high.x)&&low.x!==high.x)return `Plotted values range from ${fmt(low.y)} to ${fmt(high.y)}${suffix}; the highest point is ${high.name?`${high.name}, `:''}${fmt(high.x)}.`;return `Highest plotted value: ${fmt(high.y)}${suffix}.`;}
 const values=data.flatMap(t=>Array.isArray(t.z)?t.z.flat().map(Number):[]).filter(Number.isFinite);
 if(values.length){const min=Math.min(...values),max=Math.max(...values);return `Measured cells span ${fmt(min)} to ${fmt(max)}; blank cells remain missing in the source data.`;}
 return '';
}
function saveCsv(data,filename){
 const rows=[];
 for(const trace of data){
  const name=trace.name||trace.type||'Series';
  if(Array.isArray(trace.z)){for(let yi=0;yi<trace.z.length;yi++){const row=trace.z[yi];if(Array.isArray(row)){for(let xi=0;xi<row.length;xi++)rows.push([name,trace.x?.[xi]??xi,trace.y?.[yi]??yi,row[xi]]);}else rows.push([name,trace.x?.[yi]??yi,row]);}}
  else if(Array.isArray(trace.y)){for(let i=0;i<trace.y.length;i++)rows.push([name,trace.x?.[i]??i,trace.y[i]]);}
 }
 if(!rows.length)return;
 const csv=[['Series','X','Y / value'],...rows].map(row=>row.map(csvEscape).join(',')).join('\n');const url=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download=filename.replace(/\.(png|csv)$/i,'')+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}

export default function Chart({data=[],layout={},height=300,config={},insight,source='ClimateLens dataset',filename='climatelens-chart',showInsight=true}){
 const plotRef=useRef(null),shellRef=useRef(null);const [fullscreen,setFullscreen]=useState(false),[headerTarget,setHeaderTarget]=useState(null),[plotReady,setPlotReady]=useState(false);
 useEffect(()=>{const update=()=>setFullscreen(Boolean(document.fullscreenElement));document.addEventListener('fullscreenchange',update);const head=shellRef.current?.closest('.chart-card')?.querySelector('.card-head');if(head)setHeaderTarget(head);const observer=new IntersectionObserver(entries=>{if(entries.some(entry=>entry.isIntersecting)){setPlotReady(true);observer.disconnect();}},{rootMargin:'180px 0px'});if(shellRef.current)observer.observe(shellRef.current);return()=>{observer.disconnect();document.removeEventListener('fullscreenchange',update);};},[]);
 const onInitialized=useCallback((figure,graphDiv)=>{plotRef.current=graphDiv;},[]);
 const onUpdate=useCallback((figure,graphDiv)=>{plotRef.current=graphDiv;},[]);
 const finalLayout=useMemo(()=>{
  const merged={...layoutBase,...layout,font:{...layoutBase.font,...layout.font},margin:{...layoutBase.margin,...layout.margin},legend:{...layoutBase.legend,...layout.legend},hoverlabel:{...layoutBase.hoverlabel,...layout.hoverlabel},xaxis:{...layoutBase.xaxis,...layout.xaxis},yaxis:{...layoutBase.yaxis,...layout.yaxis},height:layout.height??height,autosize:true};
  if(layout.polar)merged.polar={...layout.polar,radialaxis:{...axis,...layout.polar.radialaxis},angularaxis:{...axis,...layout.polar.angularaxis}};
  for(const key of Object.keys(layout))if(/^([xy]axis)\d+$/.test(key))merged[key]={...axis,...layout[key]};
  return merged;
 },[layout,height]);
 const note=useMemo(()=>insight||chartInsight(data,layout),[insight,data,layout]);
 const toggleFullscreen=async()=>{const target=plotRef.current?.closest('.chart-card')||plotRef.current;if(!target)return;try{if(document.fullscreenElement){await document.exitFullscreen();}else await target.requestFullscreen?.();}catch{setFullscreen(false);}};
 const downloadPng=async()=>{if(!plotRef.current)return;const {default:Plotly}=await import('plotly.js-dist-min');Plotly.downloadImage(plotRef.current,{format:'png',filename,width:1400,height:900,scale:2});};
 const resetView=async()=>{const graph=plotRef.current;if(!graph)return;const axes={};for(const key of Object.keys(graph._fullLayout||{}))if(/^([xy]axis)\d*$/.test(key))axes[`${key}.autorange`]=true;if(Object.keys(axes).length){const {default:Plotly}=await import('plotly.js-dist-min');Plotly.relayout(graph,axes);}};
 const actions=<div className="chart-actions" aria-label="Chart actions"><button type="button" title={fullscreen?'Exit full screen':'Expand chart'} aria-label={fullscreen?'Exit full screen':'Expand chart'} onClick={toggleFullscreen}>{fullscreen?<Shrink size={14}/>:<Expand size={14}/>}</button><button type="button" title="Download PNG" aria-label="Download chart as PNG" onClick={downloadPng}><Download size={14}/></button><button type="button" title="Download CSV" aria-label="Download chart data as CSV" onClick={()=>saveCsv(data,filename)}><span className="csv-action-label">CSV</span></button><button type="button" title="Reset chart view" aria-label="Reset chart view" onClick={resetView}><RotateCcw size={14}/></button></div>;
 return <div className="chart-shell" ref={shellRef}>{headerTarget?createPortal(actions,headerTarget):<div className="chart-toolbar">{actions}</div>}{plotReady?<Suspense fallback={<div className="chart-plot-placeholder" style={{height}} aria-hidden="true"/>}><PlotlyChart data={data} layout={finalLayout} config={{responsive:true,displayModeBar:false,displaylogo:false,scrollZoom:false,...config,displayModeBar:false}} onInitialized={onInitialized} onUpdate={onUpdate} useResizeHandler style={{width:'100%',height}} className="chart-plot"/></Suspense>:<div className="chart-plot-placeholder" style={{height}} aria-hidden="true"/>}<div className="chart-caption"><span>{source}</span>{showInsight&&note&&<p>{note}</p>}</div></div>;
}
