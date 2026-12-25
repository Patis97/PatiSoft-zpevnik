// Vlastní ikony zpěvníku (tah 2 px, kulaté konce) – stejný styl jako PatiSoft English.
const P={
 home:<><path d="M4 11.5 12 5l8 6.5"/><path d="M6 10v9.5h4.5V15h3v4.5H18V10"/></>,
 songs:<><path d="M9 18V6l10-2v12"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="16.5" cy="16" r="2.5"/></>,
 books:<><path d="M5 4.5h4.5v15H5z"/><path d="M9.5 6.5H14v13H9.5z"/><path d="m14.6 7.2 3.9-1 3 12.4-3.9 1z"/></>,
 chords:<><rect x="5" y="3.5" width="14" height="17" rx="2"/><path d="M9.7 3.5v17M14.3 3.5v17M5 8.5h14M5 13.5h14"/><circle cx="12" cy="11" r="1.3" fill="currentColor"/></>,
 tuner:<><path d="M5 17a8.5 8.5 0 1 1 14 0"/><path d="m12 15 3.5-6"/><circle cx="12" cy="15.3" r="1.4"/><path d="M12 6v1.5M6.6 9.2l1 .8M17.4 9.2l-1 .8"/></>,
 metro:<><path d="M9 3.5h6l3.5 17h-13z"/><path d="M8 15.5h8"/><path d="m12 15.5 4-9"/></>,
 gear:<><path d="M10.3 3.6a1.8 1.8 0 0 1 3.4 0l.3.9a1.8 1.8 0 0 0 2.5 1l.8-.4a1.8 1.8 0 0 1 2.4 2.4l-.4.8a1.8 1.8 0 0 0 1 2.5l.9.3a1.8 1.8 0 0 1 0 3.4l-.9.3a1.8 1.8 0 0 0-1 2.5l.4.8a1.8 1.8 0 0 1-2.4 2.4l-.8-.4a1.8 1.8 0 0 0-2.5 1l-.3.9a1.8 1.8 0 0 1-3.4 0l-.3-.9a1.8 1.8 0 0 0-2.5-1l-.8.4a1.8 1.8 0 0 1-2.4-2.4l.4-.8a1.8 1.8 0 0 0-1-2.5l-.9-.3a1.8 1.8 0 0 1 0-3.4l.9-.3a1.8 1.8 0 0 0 1-2.5l-.4-.8a1.8 1.8 0 0 1 2.4-2.4l.8.4a1.8 1.8 0 0 0 2.5-1z"/><circle cx="12" cy="12" r="3"/></>,
 data:<><ellipse cx="12" cy="6" rx="7.5" ry="2.8"/><path d="M4.5 6v6c0 1.6 3.4 2.8 7.5 2.8s7.5-1.2 7.5-2.8V6"/><path d="M4.5 12v6c0 1.6 3.4 2.8 7.5 2.8s7.5-1.2 7.5-2.8v-6"/></>,
 arrow:<path d="m9 5 7 7-7 7"/>,
 sun:<><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M21.5 12h-2M4.5 12h-2M18.7 5.3l-1.4 1.4M6.7 17.3l-1.4 1.4M18.7 18.7l-1.4-1.4M6.7 6.7 5.3 5.3"/></>,
 moon:<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>,
 sound:<><path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11"/></>,
 palette:<><path d="M12 3.5a8.5 8.5 0 0 0 0 17c1.3 0 1.8-.9 1.4-1.9-.5-1.2.2-2.4 1.6-2.4h2a3.5 3.5 0 0 0 3.5-3.6C20.4 7.6 16.6 3.5 12 3.5z"/><circle cx="7.8" cy="11" r="1.1" fill="currentColor"/><circle cx="10.5" cy="7.5" r="1.1" fill="currentColor"/><circle cx="15" cy="7.8" r="1.1" fill="currentColor"/></>,
 skin:<><rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><path d="M3.5 9h17M8.5 9v10.5"/></>,
 cal:<><rect x="4" y="5" width="16" height="15" rx="2.5"/><path d="M4 10h16M8.5 3v4M15.5 3v4"/></>,
 more:<><circle cx="5.5" cy="12" r="1.4" fill="currentColor"/><circle cx="12" cy="12" r="1.4" fill="currentColor"/><circle cx="18.5" cy="12" r="1.4" fill="currentColor"/></>,
 info:<><circle cx="12" cy="12" r="8.5"/><path d="M12 11v5.5M12 7.6v.1"/></>,
 check:<path d="m5 12.5 4.5 4.5L19 7.5"/>,
 search:<><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/></>,
 plus:<path d="M12 5v14M5 12h14"/>,
 link:<><path d="M10 14a4.5 4.5 0 0 0 6.4 0l3-3a4.5 4.5 0 0 0-6.4-6.4l-1 1"/><path d="M14 10a4.5 4.5 0 0 0-6.4 0l-3 3a4.5 4.5 0 0 0 6.4 6.4l1-1"/></>,
 mic:<><rect x="9" y="3.5" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21"/></>,
 star:<path d="m12 4 2.4 5 5.4.6-4 3.7 1.1 5.4L12 16l-4.9 2.7 1.1-5.4-4-3.7 5.4-.6z"/>,
 user:<><circle cx="12" cy="8.5" r="3.8"/><path d="M4.5 20a7.5 7.5 0 0 1 15 0"/></>,
};
export const Ico=({n,className='w-6 h-6'})=><svg viewBox="0 0 24 24" className={className} fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{P[n]}</svg>;
export const EASE=[.22,1,.36,1];
