// At most six jobs, so we can inspect all 64 subsets and the next time threshold.
const planEngine = (() => {
  'use strict'

  function scores(eligible, plan) {
    const secondary = plan.keys.reduce((n, k) =>
      n + (eligible[k].priority === 'secondary' ? eligible[k].points : 0), 0)
    return {primary: plan.points - secondary, secondary}
  }

  // Secondary points break ties in primary value, regardless of the raw total.
  function byValue(eligible, a, b) {
    const left = scores(eligible, a), right = scores(eligible, b)
    return right.primary - left.primary || right.secondary - left.secondary
  }

  function rank(eligible, slots) {
    const plans = [{keys: [], minutes: 0, points: 0}]
    for (const key of Object.keys(eligible).sort()) {
      const job = eligible[key]
      if ('priority' in job && !['primary', 'secondary'].includes(job.priority)) {
        throw new TypeError('Use primary or secondary for priority')
      }
      for (const plan of plans.slice()) {
        if (plan.keys.length < slots) {
          plans.push({
            keys: [...plan.keys, key],
            minutes: plan.minutes + job.minutes,
            points: plan.points + job.points
          })
        }
      }
    }
    // A–F are single-letter identifiers. Match decide.allocate's tuple ordering.
    return plans.sort((a, b) => {
      const left = a.keys.join(''), right = b.keys.join('')
      return byValue(eligible, a, b) || a.minutes - b.minutes || (left < right ? -1 : left > right ? 1 : 0)
    })
  }

  function allocate(eligible, minutes, slots) {
    const [chosen, alternative = null] = rank(eligible, slots)
      .filter(p => p.minutes <= minutes).slice(0, 2)
      .map(p => ({...p, spare: minutes - p.minutes}))
    const tradeoff = alternative && {
      gain: chosen.keys.filter(k => !alternative.keys.includes(k)),
      give_up: alternative.keys.filter(k => !chosen.keys.includes(k)),
      extra_minutes: chosen.minutes - alternative.minutes,
      extra_points: chosen.points - alternative.points
    }
    return {chosen, alternative, tradeoff}
  }

  function nextBudget(eligible, slots, chosen) {
    const better = rank(eligible, slots).filter(p => byValue(eligible, p, chosen) < 0)
    return better.length ? Math.min(...better.map(p => p.minutes)) : null
  }

  // Fictional assessments checked against benchmarks/weekly_work.py.
  function weeklyWork(focus) {
    const status = {
      trial: {A: 'aligned', B: 'limited'},
      coach: {A: 'unknown', B: 'aligned'}
    }[focus]
    const jobs = {}
    for (const [key, practice] of Object.entries(status)) {
      jobs[key] = {minutes: 30, points: 4, practice,
        priority: practice === 'aligned' ? 'primary' : 'secondary'}
    }
    return {jobs, first: allocate(jobs, 30, 1).chosen.keys[0]}
  }

  return {allocate, nextBudget, scores, weeklyWork}
})()

if (typeof module !== 'undefined') module.exports = planEngine
