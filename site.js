document.querySelectorAll('.pp').forEach(function(b){var v=document.getElementById(b.dataset.for);
b.onclick=function(){v.paused?v.play():v.pause()};
v.onplay=function(){b.textContent='Pause'};v.onpause=v.onended=function(){b.textContent='Play'};});
