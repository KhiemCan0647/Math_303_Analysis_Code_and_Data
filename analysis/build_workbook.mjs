import fs from 'node:fs/promises';
import path from 'node:path';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';

// Usage: node build_workbook.mjs /absolute/path/to/biathlon_2022
const outputDir=process.argv[2];
if (!outputDir || !path.isAbsolute(outputDir)) throw Error('Supply an absolute output directory.');
const d=JSON.parse(await fs.readFile(path.join(outputDir,'data/workbook_data.json'),'utf8'));
const wb=Workbook.create();
const results=wb.worksheets.add('Results');
const bouts=wb.worksheets.add('Bouts');
const shots=wb.worksheets.add('Shots');
const guide=wb.worksheets.add('Guide');
const ink='#263343', muted='#596577', blue='#23669D', pale='#EDF3F8', orange='#BA6130';
function col(n){let s='';for(n++;n;n=Math.floor((n-1)/26))s=String.fromCharCode(65+(n-1)%26)+s;return s;}
function base(s,r){s.showGridLines=false;s.getRange(r).format.font={name:'Arial',size:10,color:ink};s.getRange(r).format.verticalAlignment='center';}
function header(s,r){s.getRange(r).format={fill:ink,font:{name:'Arial',size:10,color:'#FFFFFF',bold:true},wrapText:true,horizontalAlignment:'center',verticalAlignment:'center',rowHeight:32};}
function writeTable(sheet, records, name){
  const keys=Object.keys(records[0]);const end=records.length+1;const last=col(keys.length-1);
  base(sheet,`A1:${last}${end}`);
  sheet.getRange(`A1:${last}${end}`).values=[keys,...records.map(x=>keys.map(k=>x[k]??null))];
  sheet.getRange(`A1:${last}${end}`).format.columnWidth=16;
  sheet.getRange(`A2:${last}${end}`).format.rowHeight=18;
  const table=sheet.tables.add(`A1:${last}${end}`,true,name);table.style='TableStyleMedium2';
  header(sheet,`A1:${last}1`);sheet.getRange(`A1:${last}1`).format.rowHeight=42;
  sheet.freezePanes.freezeRows(1);
  for(let i=0;i<keys.length;i++){
    const key=keys[i];const range=sheet.getRange(`${col(i)}2:${col(i)}${end}`);
    if(key==='target_code'){range.setNumberFormat('@');range.format.horizontalAlignment='left';}
    else if(key==='accuracy')range.setNumberFormat('0.0%');
    else if(key.endsWith('_s'))range.setNumberFormat('0.0');
    else if(['hits','misses','bout','bib','lane','year','source_rank','source_line','shot_number','hit','interval_count','standing','late_bout','target_index_hit'].includes(key))range.setNumberFormat('0');
    if(['source_interval_text','data_note','time_status','interval_status'].includes(key))sheet.getRange(`${col(i)}1:${col(i)}${end}`).format.columnWidth=key==='data_note'?65:34;
    if(['family_name','given_name','source_file'].includes(key))sheet.getRange(`${col(i)}1:${col(i)}${end}`).format.columnWidth=24;
    if(key==='target_index_hit')sheet.getRange(`${col(i)}1:${col(i)}${end}`).format.columnWidth=24;
  }
  return keys;
}
const bkeys=writeTable(bouts,d.bouts,'Bouts2022');
writeTable(shots,d.shots,'Shots2022');
const nr=d.bouts.length+1;
// A nonnumeric prefix preserves leading zeros in the calculation engine's MID input.
const hitFormula='='+[1,2,3,4,5].map(k=>`IF(MID("x"&P2,${k+1},1)="0",0,1)`).join('+');
for(const [column,formula] of [['F',hitFormula],['G','=5-F2'],['H','=F2/5'],
  ['AD','=IF(W2=5,SUM(R2:U2),"")'],['AE','=IF(W2=5,SUM(Q2:U2),"")']]){
  bouts.getRange(`${column}2`).formulas=[[formula]];
  bouts.getRange(`${column}2:${column}${nr}`).fillDown();
}
// Incomplete interval status and source repair remain explicit columns, not just colors.
bouts.getRange(`X2:X${nr}`).conditionalFormats.add('containsText',{text:'incomplete',format:{fill:'#FFF0D2',font:{color:'#7A4E00'}}});
bouts.getRange(`AC2:AC${nr}`).conditionalFormats.add('containsText',{text:'repair',format:{fill:'#FFF0D2',font:{color:'#7A4E00'}}});

base(results,'A1:K53');results.tabColor=blue;
results.getRange('A1:K53').format.columnWidth=15;
results.getRange('A2').values=[['2022 Olympic shooting analysis']];results.getRange('A2').format.font={name:'Arial',size:16,bold:true,color:ink};
results.getRange('A3').values=[['712 bouts from 178 athletes. Predictor: the separate source Time column (seconds).']];results.getRange('A3').format.font={name:'Arial',size:10,italic:true,color:muted};
results.getRange('A5:K5').values=[['Event','Position','Bouts','Mean time (s)','Observed accuracy','Intercept at 30 s','Time slope','Predicted at 25 s','Predicted at 30 s','Change (pp)','Slope p-value']];header(results,'A5:K5');
const primary=d.summary.filter(x=>x.year===2022);
results.getRange('A6:K9').values=primary.map(x=>[x.event,x.position,null,null,null,x.intercept_at_30s,x.slope_per_s,null,null,null,x.slope_wald_p]);
for(let r=6;r<=9;r++){
 results.getRange(`C${r}:E${r}`).formulas=[[
   `=COUNTIFS('Bouts'!$B$2:$B$${nr},A${r},'Bouts'!$D$2:$D$${nr},B${r})`,
   `=AVERAGEIFS('Bouts'!$E$2:$E$${nr},'Bouts'!$B$2:$B$${nr},A${r},'Bouts'!$D$2:$D$${nr},B${r})`,
   `=SUMIFS('Bouts'!$F$2:$F$${nr},'Bouts'!$B$2:$B$${nr},A${r},'Bouts'!$D$2:$D$${nr},B${r})/(5*C${r})`]];
 results.getRange(`H${r}:J${r}`).formulas=[[`=1/(1+EXP(-(F${r}+G${r}*(25-30))))`,`=1/(1+EXP(-F${r}))`,`=100*(I${r}-H${r})`]];
}
results.getRange('C6:C9').setNumberFormat('0');results.getRange('D6:D9').setNumberFormat('0.0');
results.getRange('E6:E9').setNumberFormat('0.0%');results.getRange('F6:G9').setNumberFormat('0.00000');
results.getRange('H6:I9').setNumberFormat('0.00%');results.getRange('J6:J9').setNumberFormat('0.00');
results.getRange('K6:K9').setNumberFormat('0.00E+00');results.getRange('A6:K9').format.rowHeight=25;
results.getRange('A11').values=[['All four slopes are negative. Women standing is weaker: its two-sided slope p-value is about 0.058.']];
results.getRange('A12').values=[['The slope is a change in log-odds per second; it is not a percentage-point change.']];
results.getRange('A13').values=[['Estimates and p-values are fitted externally by the supplied Python script. Rerun it after editing source data.']];
results.getRange('A11:A13').format.font={name:'Arial',size:10,color:muted};

results.getRange('A16').values=[['2022 model coefficients']];results.getRange('A16').format.font={name:'Arial',size:14,bold:true};
results.getRange('A18:F18').values=[['Event','beta_0','beta_1','beta_2','beta_3','Position interaction p-value']];header(results,'A18:F18');results.getRange('F18').format.rowHeight=42;
for(const [i,event]of ['Men','Women'].entries()){
 const m=d.models['2022'][event];results.getRange(`A${19+i}:F${19+i}`).values=[[event,...m.beta,m.interaction_p]];
}
results.getRange('B19:E20').setNumberFormat('0.000000');results.getRange('F19:F20').setNumberFormat('0.000000');
results.getRange('A22').values=[['Model: logit(p) = beta_0 + beta_1 (t - 30) + beta_2 S + beta_3 (t - 30) S. S = 1 standing, 0 prone.']];
results.getRange('A23').values=[['Uncertainty: athlete-clustered sandwich covariance with the same finite-sample correction as the 2026 analysis.']];

results.getRange('A26').values=[['2022 and 2026 comparison']];results.getRange('A26').format.font={name:'Arial',size:14,bold:true};
results.getRange('A28:G28').values=[['Event','Position','2022 slope','2026 slope','2022 at 30 s','2026 at 30 s','Comparison']];header(results,'A28:G28');
primary.forEach((s,i)=>{
 const r=29+i; const old=d.summary.find(x=>x.year===2026&&x.event===s.event&&x.position===s.position);
 results.getRange(`A${r}:G${r}`).values=[[s.event,s.position,null,old?.slope_per_s??null,null,old?.p30??null,'Both downward']];
 results.getRange(`C${r}`).formulas=[[`=G${6+i}`]];results.getRange(`E${r}`).formulas=[[`=I${6+i}`]];
});
results.getRange('C29:D32').setNumberFormat('0.00000');results.getRange('E29:F32').setNumberFormat('0.00%');
results.getRange('A34').values=[['This compares fitted directions and values. No formal cross-year equality test or causal intervention was performed.']];

results.getRange('A37').values=[['Expected shooting-plus-penalty cost']];results.getRange('A37').format.font={name:'Arial',size:14,bold:true};
results.getRange('A39:E39').values=[['Event','Position','Cost at 25 s','Cost at 30 s','Change (s)']];header(results,'A39:E39');
for(let i=0;i<4;i++){
 const r=40+i, sr=6+i;
 results.getRange(`A${r}:E${r}`).formulas=[[`=A${sr}`,`=B${sr}`,`=25+300*(1-H${sr})`,`=30+300*(1-I${sr})`,`=D${r}-C${r}`]];
}
results.getRange('C40:E43').setNumberFormat('0.00');
results.getRange('A45').values=[['C(t,S) = t + 300[1 - p(t,S)]. Costs are conditional model expectations in seconds, not advice to change pace.']];
results.getRange('A47').values=[['Data notes']];results.getRange('A47').format.font={name:'Arial',size:14,bold:true};
results.getRange('A49').values=[['Zhang Chunyu, bout 4: missing text value recovered from website (32.5 s); original blank retained.']];
results.getRange('A50').values=[['Zhang Chunyu, bout 3, and Polona Klemencic, bout 2: four intervals each; retained in total-time analysis.']];
results.getRange('A51').values=[['Women’s source filename has the men’s date; the event itself is February 7, 2022.']];
results.getRange('A52').values=[['The newer group-report TXT/PDF was not available during this analysis. Methods match the earlier outline and code.']];
for(const [a,b]of [[22,23],[34,34],[45,45],[49,52]])results.getRange(`A${a}:A${b}`).format.font={name:'Arial',size:10,color:muted};

base(guide,'A1:B66');guide.tabColor='#8293A4';guide.getRange('A1:A66').format.columnWidth=29;guide.getRange('B1:B66').format.columnWidth=112;
guide.getRange('A2').values=[['Data guide']];guide.getRange('A2').format.font={name:'Arial',size:16,bold:true};
const notes=[
 ['Scope','Men: 92 athletes, 368 bouts, 1,840 shots. Women: 86 athletes, 344 bouts, 1,720 shots. Only the supplied Shooting tables are converted.'],
 ['Analysis time','shooting_time_s is the separately reported total bout Time. It is not sum_intervals_s or first_to_fifth_s.'],
 ['Observation','One Bouts row is a five-shot bout. Prone: bouts 1 and 3; standing: bouts 2 and 4.'],
 ['Target code','Five-character text code in left-to-right target order. Nonzero digits identify chronological hit shot numbers. 0 denotes an unhit target. Leading zeros are preserved.'],
 ['Incomplete intervals','Two bouts have only four intervals. Their raw text is retained, but all five chronological interval cells and both derived sums are blank because the missing position is uncertain.'],
 ['Missing time repair','Zhang Chunyu (M064), bout 4: the upload ends before the final Time. 32.5 s was verified on the live men’s Shooting table. source_total_time_s remains blank.'],
 ['Women’s event date','The uploaded filename says February 8, but its contents match the women’s February 7, 2022 event. race_date records the verified event date. Original filename is retained in the archive.'],
 ['Header cleanup','A repeated column-header line in the women’s file was removed. Tied source ranks were preserved; bib and event identify athletes within the race.'],
 ['Men’s source',d.sources.Men.url],['Women’s source',d.sources.Women.url],
 ['Reproduction','Run analyze_biathlon_2022.py --reference-2026 data/bouts_2026_reference.csv. The script fits models and regenerates CSVs, PNGs and vector PDFs.'],
 ['Model uncertainty','Clustered standard errors allow dependence among one athlete’s four bouts. They do not control for athlete skill or common weather. Figures intentionally contain no confidence shading.'],
 ['Historical comparison','2026 estimates were refitted from the earlier Biathlon_2026_Shooting workbook. Years were fitted separately; athlete_id is only unique within a year.'],
 ['Report access','At creation, the newer group-report TXT/PDF was not visible. The earlier Math_303_Group_Project_outline and fitted code establish the current method.']
];
guide.getRange(`A4:B${3+notes.length}`).values=notes;
guide.getRange(`A4:A${3+notes.length}`).format.font={name:'Arial',size:10,bold:true,color:ink};
guide.getRange(`B4:B${3+notes.length}`).format.wrapText=true;guide.getRange(`A4:B${3+notes.length}`).format.rowHeight=44;
guide.getRange('A20:B20').values=[['Field','Definition']];header(guide,'A20:B20');
const dict={athlete_id:'Race-local identifier: M/W plus the bib padded to three digits. Do not link athletes across years with this field.',
 event:'Men or Women.',bout:'Chronological shooting bout, 1 through 4.',position:'Prone for bouts 1/3, Standing for bouts 2/4.',
 shooting_time_s:'Analysis predictor: reported total bout time in seconds, including the one verified source repair.',
 hits:'Count of nonzero target-code digits (0–5). Workbook formula.',misses:'5 minus hits. Workbook formula.',accuracy:'hits / 5, stored as a fraction and displayed as a percentage.',
 standing:'Position indicator: standing = 1, prone = 0.',late_bout:'1 for bouts 3/4, otherwise 0. Retained but not used in the fitted model.',
 family_name:'Family name exactly as supplied, including current surnames used by the website.',given_name:'Given name exactly as supplied.',nation:'Nation code exactly as supplied.',bib:'Race bib number.',lane:'Shooting lane.',
 target_code:'Original five-character target code stored as text, including leading zeros.',source_rank:'Race rank exactly as supplied; ties are possible.',
 interval_count:'Number of displayed interval values in the raw source.',interval_status:'complete or incomplete_ambiguous.',source_interval_text:'Unaltered stripped text of the displayed intervals.',
 year:'Olympic event year (2022).',race_date:'Verified ISO date: men 2022-02-08; women 2022-02-07.',
 source_total_time_s:'Numeric total time from the upload, or blank if absent. Not overwritten by a repair.',time_status:'source_text or verified_website_repair.',
 first_to_fifth_s:'Sum of intervals 2–5 only when all five intervals are present. Alternative timing metric, not fitted.',sum_intervals_s:'Sum of intervals 1–5 only when complete. Alternative timing metric, not fitted.',
 source_file:'Name of source text inside the reproducibility archive.',source_line:'1-based line number of the interval sequence in the source text.',data_note:'Specific source repair note, otherwise blank.',
 shot_number:'Shots sheet: chronological shot number, 1–5.',hit:'Shots sheet: 1 if shot_number appears as a nonzero code digit, 0 otherwise.',target_index_hit:'Shots sheet: left-to-right target index for a hit; blank for a miss.',interval_s:'Shots sheet: chronological interval in seconds, blank for an ambiguous sequence.'};
for(let k=1;k<=5;k++)dict[`shot_${k}_interval_s`]=`Interval for chronological shot ${k}, in seconds. All five cells are blank for a four-interval sequence.`;
const entries=Object.entries(dict);guide.getRange(`A21:B${20+entries.length}`).values=entries;
guide.getRange(`B21:B${20+entries.length}`).format.wrapText=true;guide.getRange(`A21:B${20+entries.length}`).format.rowHeight=32;

wb.recalculate();
const auditHits=bouts.getRange(`F2:F${nr}`).values;const auditCodes=bouts.getRange(`P2:P${nr}`).values;
const badHits=d.bouts.map((x,i)=>({i,code:auditCodes[i][0],computed:auditHits[i][0],expected:x.hits})).filter(x=>x.computed!==x.expected);
if(badHits.length)throw Error(JSON.stringify(badHits.slice(0,7)));
for (const [column,key] of [['AD','first_to_fifth_s'],['AE','sum_intervals_s']]) {
 const values=bouts.getRange(`${column}2:${column}${nr}`).values;
 for(let i=0;i<d.bouts.length;i++) {
  const expected=d.bouts[i][key]; const actual=values[i][0];
  if(expected==null ? actual!==null && actual!=='' : typeof actual!=='number' || Math.abs(actual-expected)>1e-7)
   throw Error(`Timing formula mismatch ${key}, row ${i+2}: ${actual} vs ${expected}`);
 }
}
// Check calculated results against the independently fitted/parsed data.
for(let i=0;i<4;i++){
 const row=results.getRange(`C${6+i}:J${6+i}`).values[0];const s=primary[i];
 const expect=[s.n_bouts,s.mean_time_s,s.observed_accuracy,s.intercept_at_30s,s.slope_per_s,s.p25,s.p30,s.change_25_to_30_pp];
 for(let j=0;j<expect.length;j++)if(Math.abs(row[j]-expect[j])>1e-7)throw Error(`Summary mismatch ${i},${j}: ${row[j]} vs ${expect[j]}`);
}
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#NULL!',options:{useRegex:true,maxResults:20},maxChars:1500})).ndjson);
console.log((await wb.inspect({kind:'table',range:'Results!A5:K9',include:'values,formulas',tableMaxRows:5,tableMaxCols:11,maxChars:1800})).ndjson);
await fs.mkdir(path.join(outputDir,'previews'),{recursive:true});
for(const [name,range] of [['Results','A1:K13'],['Bouts','A1:H10'],['Shots','A1:H10'],['Guide','A1:B10']]){
 const preview=await wb.render({sheetName:name,range,scale:1.3,format:'png'});
 await fs.writeFile(path.join(outputDir,'previews',`${name}.png`),new Uint8Array(await preview.arrayBuffer()));
}
const file=await SpreadsheetFile.exportXlsx(wb);await file.save(path.join(outputDir,'Biathlon_2022_Shooting.xlsx'));
console.log('Workbook saved. Summary formulas verified against Python results.');
