$design.typ()$

// ---------------------------------------------------------------------------------------------------------
// The text of the article
// ---------------------------------------------------------------------------------------------------------

#show: article.with(
  title: [$title$],
  subtitle: [$subtitle$],
  authors: ($for(by-author)$(name: "$it.name.literal$", affiliation: [$for(it.affiliations)$$it.name$$sep$, $endfor$], email: [$it.email$], url: "$it.url$"),$endfor$),
  date-label: [$published-title$],
  date: [$date$],
  description: "$description-meta$",
)

$body$
