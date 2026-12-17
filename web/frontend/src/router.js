import { createRouter, createWebHashHistory } from 'vue-router'
import SearchView from './views/SearchView.vue'
import DetailView from './views/DetailView.vue'
import MerklisteView from './views/MerklisteView.vue'

export default createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', component: SearchView },
    { path: '/paper/:id', component: DetailView, props: true },
    { path: '/merkliste', component: MerklisteView },
  ],
})
