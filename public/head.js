/*
 * head.js — runs synchronously in <head>, before first paint.
 *
 * Kept as an external file rather than inline so the Content-Security-Policy
 * can forbid inline scripts entirely (script-src 'self', no 'unsafe-inline').
 */

// Apply the saved theme before the page renders, so it never flashes the
// wrong palette. Default is dark.
(function () {
  var saved = 'dark';
  try {
    saved = localStorage.getItem('theme') || 'dark';
  } catch (e) {
    /* storage blocked: keep the default */
  }
  document.documentElement.setAttribute('data-theme', saved);
  document.documentElement.classList.add('js');
})();

// Queue stubs for Vercel Web Analytics and Speed Insights; the deferred
// scripts in <head> drain these queues once they load.
window.va = window.va || function () { (window.vaq = window.vaq || []).push(arguments); };
window.si = window.si || function () { (window.siq = window.siq || []).push(arguments); };
