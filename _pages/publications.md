---
title: "Peter Lab - Publications"
layout: gridlay
excerpt: "Peter Lab Publications"
sitemap: false
permalink: /publications/
---


# Publications


For a full list see [Google Scholar](https://scholar.google.com/citations?user=AhSCOR4AAAAJ)

{% assign number_printed = 0 %}
{% for publi in site.data.publist %}

{% assign even_odd = number_printed | modulo: 2 %}
{% if publi.highlight == 1 %}

{% if even_odd == 0 %}
<div class="row">
{% endif %}

<div class="col-sm-6 clearfix">
 <div class="well">
  <pubtit>{{ publi.title }}</pubtit>
  {% if publi.image %}
  <img src="{{ site.url }}{{ site.baseurl }}/images/pubpic/{{ publi.image }}" alt="{{ publi.image_alt | escape }}" class="img-responsive" width="33%" style="float: left" />
  {% endif %}
  {{ publi.authors | markdownify }}
  <p><strong><a target="_blank" href="{{ publi.link.url }}">{{ publi.journal }} ({{publi.year}})</a></strong></p>
  <p>{{ publi.description }}</p>
  {% if publi.image_credit %}<p><small><a href="{{ publi.image_source | default: publi.link.url }}">{{ publi.image_credit }}</a>{% if publi.image_license %} · <a href="{{ publi.image_license.url }}">{{ publi.image_license.label }}</a>{% endif %}</small></p>{% endif %}
  <p class="text-danger"><strong> {{ publi.news1 }}</strong></p>
  <p> {{ publi.news2 }}</p>
 </div>
</div>

{% assign number_printed = number_printed | plus: 1 %}

{% if even_odd == 1 %}
</div>
{% endif %}

{% endif %}
{% endfor %}

{% assign even_odd = number_printed | modulo: 2 %}
{% if even_odd == 1 %}
</div>
{% endif %}


## Full List of publications

{% assign chronological_publications = site.data.publist | sort: "year" | reverse %}
{% for publi in chronological_publications %}

  {{ publi.title }} ({{ publi.year }})<br />
  {{ publi.authors | markdownify | strip_newlines | remove: '<p>' | remove: '</p>' }}<br /><a target="_blank" href="{{ publi.link.url }}">{{ publi.journal }}</a>

{% endfor %}
