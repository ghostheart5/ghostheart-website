// Light up the section you are reading in the table of contents.
(function(){
  var links=[].slice.call(document.querySelectorAll('.toc a'));
  var io=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){
    links.forEach(function(l){l.classList.toggle('on',l.getAttribute('href')==='#'+en.target.id)})}})},{rootMargin:'-20% 0px -70% 0px'});
  document.querySelectorAll('.body section').forEach(function(s){io.observe(s)});
})();
