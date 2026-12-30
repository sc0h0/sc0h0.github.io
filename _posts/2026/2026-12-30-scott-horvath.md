---
layout: post
title: "Is Scott Horvath still Scott Horvath?"
permalink: /2026/scott-horvath/
excerpt: "I’d quite like scotthorvath.com. Unfortunately so would Scott Horvath."
---

I’d quite like [scotthorvath.com](https://scotthorvath.com/). Unfortunately so would Scott Horvath.

As of 30th December 2026 he’s a State Farm insurance agent in Windsor, Colorado, but who knows what he’ll be doing in five years’ time?

I’m the real Scott Horvath (please stand up), which is why I’ve had to put my surname first.

I’ve borrowed [Simon Willison’s git scraping idea](https://simonwillison.net/2020/Oct/9/git-scraping/) and set up [GitHub Actions](https://github.com/sc0h0/sc0h0.github.io/actions/workflows/scott-watch.yml) to check every morning whether his insurance page is still there and add a row to the table below.

It also checks the .com registry and lets me know if it looks like the domain’s up for grabs, as I’d rather not get my hopes up every time his website goes down for ten minutes.

Anyway, I’m hoping this ends up being a very short blog post.

## The daily check

<div id="scott-watch">
  <p class="sw-meta">Melbourne time · <a href="https://github.com/sc0h0/sc0h0.github.io/commits/main/_data/scott_watch.json">Git history</a> · <a href="https://github.com/sc0h0/sc0h0.github.io/blob/main/_domain_watch/check.py">Code</a></p>
  <p id="sw-note" role="status" hidden></p>
  <table aria-label="Daily checks of scotthorvath.com, latest first">
    <thead><tr><th scope="col">Day</th><th scope="col">Checked</th><th scope="col">Insurance page?</th><th scope="col">Can I buy it?</th></tr></thead>
    <tbody>
    {% assign checks = site.data.scott_watch | reverse %}
    {% for check in checks %}
      <tr data-date="{{ check.day }}">
        <th scope="row">{{ forloop.rindex }}</th>
        <td>{{ check.day | date: "%-d %b %Y" }} <small>{{ check.time }}</small></td>
        <td>{% case check.site %}{% when 'agent' %}Still there{% when 'other' %}Looks different{% else %}Couldn’t tell{% endcase %}</td>
        <td>{% case check.registry %}{% when 'registered' %}No. Registered.{% when 'possible' %}Maybe. Check now.{% else %}Couldn’t tell{% endcase %}</td>
      </tr>
    {% endfor %}
    </tbody>
  </table>
</div>
<style>
#scott-watch .sw-meta, #scott-watch #sw-note {font-size:.9em}
#scott-watch table {width:100%; border-spacing:0; border-collapse:collapse; font-size:clamp(13px,2.4vw,16px); line-height:1.35; color:inherit; margin:1em 0}
#scott-watch :is(th,td) {text-align:left; vertical-align:top; padding:.8em .45em; border:0; border-bottom:1px solid currentColor; border-color:color-mix(in srgb,currentColor 20%,transparent); white-space:normal; font-variant-numeric:tabular-nums}
#scott-watch tr > :first-child {padding-left:0}
#scott-watch tr > :last-child {padding-right:0}
#scott-watch tbody tr:first-child {background:color-mix(in srgb, currentColor 5%, transparent)}
#scott-watch td small {display:block; opacity:.75; font-size:.86em}
@media(max-width:500px){#scott-watch :is(td,th){padding:.65em .22em;overflow-wrap:anywhere}}
</style>
<script defer src="/assets/scott-watch/log.js"></script>
