import { createRouter, createWebHistory, RouteRecordRaw } from 'vue-router';
import Access from '../components/Access.vue';
import People from '../components/People.vue';
import Rooms from '../components/Rooms.vue';
import Groups from '../components/Groups.vue';
import Geral from '../components/Geral.vue';
import Member from '../components/Members.vue';
import Grp_access from '../components/Group_Access.vue';
import Users from '../components/Users.vue';

const routes: Array<RouteRecordRaw> = [
  { path: '/access', component: Access },
  { path: '/people', component: People },
  { path: '/rooms', component: Rooms },
  { path: '/geral', component: Geral},
  { path: '/group', component: Groups},
  { path: '/member', component: Member},
  { path: '/group_access', component: Grp_access},
  { path: '/User', component: Users},
  { path: '/', redirect: '/geral' }
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;