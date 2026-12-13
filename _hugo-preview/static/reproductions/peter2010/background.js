(() => {
  const {topics, references} = window.PAPER_BACKGROUND;
  const list = [...topics, {id: "references", title: "References"}];
  const element = (tag, text, className) => {
    const item = document.createElement(tag);
    if (text) item.textContent = text;
    if (className) item.className = className;
    return item;
  };

  function rejectionExample() {
    // The labels form an illustrative ranking from closest to farthest.
    const models = ["B", "B", "A", "B", "A", "B", "A", "B",
      "A", "A", "B", "A", "A", "B", "A", "B"];
    const card = element("section", null, "concept-card abc-example");
    card.append(element("h4","Try retaining more simulations"),
      element("p","In this example, models A and B have equal prior probabilities. The 16 simulations are ranked from closest to farthest, and each cell shows its generating model."));
    const label = element("label","Number of nearest simulations to keep");
    const control = element("input");
    Object.assign(control,{type:"range",min:1,max:models.length,value:6});
    const output = element("output");
    output.setAttribute("aria-live","polite");
    label.append(control,output);
    const marks = element("ol",null,"abc-simulations");
    models.forEach((model,i) => {
      const mark = element("li",model,"model-" + model.toLowerCase());
      mark.title = `Rank ${i+1}: ${model}`;
      marks.append(mark);
    });
    function update() {
      const kept = Number(control.value);
      const countB = models.slice(0,kept).filter(model=>model==="B").length;
      [...marks.children].forEach((mark,i)=>mark.classList.toggle("excluded",i>=kept));
      output.value = `${kept} kept · ${countB}/${kept} from B · ${Math.round(100*countB/kept)}% estimated probability for B`;
    }
    control.addEventListener("input",update);
    card.append(label,marks);
    update();
    return card;
  }

  function bibliography(container, selected) {
    container.append(element("p",`All ${references.length} entries in the paper’s bibliography. The list is available offline. Publication links open online.`));
    const search = element("input");
    search.type = "search";
    search.placeholder = "Filter by author, year, or title";
    search.setAttribute("aria-label","Filter bibliography");
    const items = element("ul",null,"reference-list");
    const rows = references.map(ref => {
      const row = element("li");
      row.id = ref.id;
      row.tabIndex = -1;
      row.classList.toggle("selected-reference",ref.id===selected);
      const a = element("a",ref.citation);
      a.href = ref.url;
      a.target = "_blank";
      a.rel = "noopener";
      row.append(element("div",`${ref.authors} (${ref.year})`,"reference-author"),
        a,element("span",ref.link_type,"reference-type"));
      if (ref.note) row.append(element("small",ref.note));
      items.append(row);
      return [row,`${ref.authors} ${ref.year} ${ref.citation}`.toLowerCase()];
    });
    const empty = element("p","No matching references.");
    empty.hidden = true;
    search.addEventListener("input",()=>{
      const q = search.value.trim().toLowerCase();
      let count = 0;
      for (const [row,key] of rows) {
        row.hidden = !key.includes(q);
        if(!row.hidden) count++;
      }
      empty.hidden = count !== 0;
    });
    container.append(search,items,empty);
  }

  function mount(container, nav, evidenceLink) {
    function appendCards(parent, cards, headingTag) {
      for (const info of cards) {
        const card = element("section", null, "concept-card");
        card.append(element(headingTag, info.title), element("p", info.text));
        if (info.links.length) {
          const links = element("div", null, "evidence-links");
          links.append(...info.links.map(evidenceLink));
          card.append(links);
        }
        parent.append(card);
      }
    }
    for (const item of list) {
      const anchor = evidenceLink({label:item.id==="abc" ? "ABC basics"
        : item.id==="models" ? "Models and procedures" : item.title,href:"#background/"+item.id});
      anchor.className="topic-link";
      nav.append(anchor);
    }
    return (id, selected) => {
      const topic = list.find(x=>x.id===id) || list[0];
      for (const anchor of nav.children) {
        if (anchor.hash==="#background/"+topic.id) anchor.setAttribute("aria-current","true");
        else anchor.removeAttribute("aria-current");
      }
      container.replaceChildren(element("h2",topic.title,"background-title"));
      if (topic.id==="references") {
        bibliography(container,selected);
        return topic.id;
      }
      if(topic.intro) container.append(element("p",topic.intro,"background-intro"));
      if (topic.groups) {
        for (const group of topic.groups) {
          const section = element("section", null, "concept-group");
          section.append(element("h3", group.title));
          appendCards(section, group.cards, "h4");
          if (group.demo) section.append(rejectionExample());
          container.append(section);
        }
      } else {
        appendCards(container, topic.cards, "h3");
      }
      return topic.id;
    };
  }

  window.mountPaperBackground = mount;
})();
