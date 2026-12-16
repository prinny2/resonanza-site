/* Home only: well-documentation grid and the three-questions cross-section. */
(function(){
 var d=document;
 // One dot per well with a recorded Açu top: 11 base, 56 top only, 380 silent
 var g=d.getElementById('lit');if(g){var s='';for(var k=0;k<447;k++){s+='<circle cx="'+(12+(k%30)*20)+'" cy="'+(12+Math.floor(k/30)*20)+'" r="6.5" fill="var('+(k<11?'--agua':k<67?'--gold':'--line2')+')"/>';}g.innerHTML=s;}
 // Three questions <-> cross-section
 var qs=[].slice.call(d.querySelectorAll('.q')),cs=d.getElementById('corte');
 qs.forEach(function(q){q.addEventListener('click',function(){qs.forEach(function(x){var on=x===q;x.setAttribute('aria-expanded',on);d.getElementById(x.getAttribute('aria-controls')).hidden=!on;});cs.dataset.q=q.dataset.k;});});
})();
