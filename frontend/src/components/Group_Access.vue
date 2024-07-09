<template>
  <v-container>
    <v-text-field
        v-model="search"
        label="Search"
        prepend-inner-icon="mdi-magnify"
        variant="outlined"
        hide-details
        single-line
      ></v-text-field>
    <v-btn color="primary" @click="openAddDialog">Add Group Access</v-btn>
    <v-data-table
      :headers="headers"
      :items="filteredItems"
      class="elevation-1"
      item-value="id"
      item-key="id"
      :search="search"
    >
      <template v-slot:item.action="{ item }">
        <v-icon small @click="editItem(item)">
          mdi-pencil
        </v-icon>
        <v-icon small @click="deleteItem(item)">
          mdi-delete
        </v-icon>
      </template>
    </v-data-table>

    <!-- Edit Dialog -->
    <v-dialog v-model="dialog" max-width="500px">
      <v-card>
        <v-card-title>
          <span class="headline">{{ formTitle }}</span>
        </v-card-title>
        <v-card-text>
          <v-form ref="form" v-model="valid" lazy-validation>
            <v-text-field v-model="editedItem.group_name" label="Group Name" :rules="rules" required></v-text-field>
            <v-text-field v-model="editedItem.room_name" label="Room Name" :rules="rules" required></v-text-field>
            <v-text-field v-model="editedItem.floor" label="Floor" :rules="rules" required></v-text-field>
            <v-text-field v-model="editedItem.observations" label="Observations" :rules="rules" required></v-text-field>
            <v-text-field v-model="editedItem.date" label="Date" :rules="rules" type="date" required></v-text-field>
          </v-form>
        </v-card-text>
        <v-card-actions>
          <v-spacer></v-spacer>
          <v-btn color="blue darken-1" text @click="closeEditDialog">Cancel</v-btn>
          <v-btn color="blue darken-1" text @click="saveEdit">Save</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Add Dialog -->
    <v-dialog v-model="addDialog" max-width="500px">
      <v-card>
        <v-card-title>
          <span class="headline">Add Group Access</span>
        </v-card-title>
        <v-card-text>
          <v-form ref="addForm" v-model="addValid" lazy-validation>
            <v-text-field v-model="newItem.group_name" label="Group Name" :rules="rules" required></v-text-field>
            <v-text-field v-model="newItem.room_name" label="Room Name" :rules="rules" required></v-text-field>
            <v-text-field v-model="newItem.floor" label="Floor" :rules="rules" required></v-text-field>
            <v-text-field v-model="newItem.observations" label="Observations" ></v-text-field>
            <v-text-field v-model="newItem.date" label="Date" type="date" required></v-text-field>
          </v-form>
        </v-card-text>
        <v-card-actions>
          <v-spacer></v-spacer>
          <v-btn color="blue darken-1" text @click="closeAddDialog">Cancel</v-btn>
          <v-btn color="blue darken-1" text @click="saveAdd">Save</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
</template>

<script lang="ts">
import { defineComponent, ref, onMounted, computed } from 'vue';
import axios from 'axios';

interface Grp_Access {
  id?: number; // Make ID optional for new entries
  group_name: string;
  room_name: string;
  floor: string;
  created_at: string;
  modified_at: string;
  observations: string;
  date: string;
}

export default defineComponent({
  setup() {
    const headers = ref([
      { text: 'Group Name', value: 'group_name', title: 'Group Name'},
      { text: 'Room Name', value: 'room_name', title: 'Room Name'},
      { text: 'Floor', value: 'floor', title: 'Floor'},
      { text: 'Created At', value: 'created_at', title: 'Created At'},
      { text: 'Modified At', value: 'modified_at', title: 'Modified At'},
      { text: 'Observations', value: 'observations', title: 'Observations'},
      { text: 'Actions', value: 'action', sortable: false }
    ]);

    const items = ref<Grp_Access[]>([]);
    const search = ref('');
    const dialog = ref(false);
    const addDialog = ref(false);
    const editedItem = ref<Grp_Access | null>(null);
    const newItem = ref<Grp_Access>({
      group_name: '',
      room_name: '',
      floor: '',
      created_at: '',
      modified_at: '',
      observations: '',
      date: ''
    });
    const valid = ref(false);
    const addValid = ref(false);

    const rules = [
      (v: any) => !!v || 'Required',
    ];

    const formTitle = ref('');

    const closeEditDialog = () => {
      dialog.value = false;
    };

    const closeAddDialog = () => {
      addDialog.value = false;
    };

    const saveEdit = () => {
      if (valid.value && editedItem.value) {
        axios.put('http://127.0.0.1:5000/group_access', editedItem.value)
          .then(response => {
            const index = items.value.findIndex((item) => item.group_name === editedItem.value?.group_name && item.room_name === editedItem.value?.room_name);
            if (index !== -1) {
              items.value.splice(index, 1, editedItem.value);
            }
            closeEditDialog();
          })
          .catch(err => {
            console.error('Axios error:', err);
          });
      }
    };

    const saveAdd = () => {
      if (addValid.value && newItem.value) {
        axios.post('http://127.0.0.1:5000/group_access', newItem.value)
          .then(response => {
            items.value.push({ ...newItem.value, id: Date.now() });
            closeAddDialog();
          })
          .catch(err => {
            console.error('Axios error:', err);
          });
      }
    };

    const openAddDialog = () => {
      newItem.value = {
        group_name: '',
        room_name: '',
        floor: '',
        created_at: '',
        modified_at: '',
        observations: '',
        date: ''
      };
      addDialog.value = true;
    };

    const editItem = (item: Grp_Access) => {
      editedItem.value = { ...item };
      formTitle.value = 'Edit Item';
      dialog.value = true;
    };

    const deleteItem = (item: Grp_Access) => {
      axios.delete('http://127.0.0.1:5000/group_access', {
        params: {
           group_name: item.group_name,
          room_name: item.room_name
        }
      })
      .then(response => {
        const index = items.value.findIndex((i) => i.id === item.id);
        if (index !== -1) {
          items.value.splice(index, 1);
        }
      })
      .catch(err => {
        console.error('Axios error:', err);
      });
    };

    const filteredItems = computed(() => {
      if (!search.value) {
        return items.value;
      }
      return items.value.filter((item) => {
        return Object.values(item).some((value) =>
          String(value).toLowerCase().includes(search.value.toLowerCase())
        );
      });
    });

    onMounted(() => {
      axios.get<Grp_Access[]>('http://127.0.0.1:5000/group_access')
        .then(response => {
          items.value = response.data.map((item, index) => ({ ...item, id: index + 1 })); // Add unique ID to each item
        })
        .catch(err => {
          console.error('Axios error:', err);
        });
    });

    return {
      headers,
      items,
      search,
      dialog,
      addDialog,
      editedItem,
      newItem,
      valid,
      addValid,
      rules,
      formTitle,
      closeEditDialog,
      closeAddDialog,
      saveEdit,
      saveAdd,
      openAddDialog,
      editItem,
      deleteItem,
      filteredItems
    };
  }
});
</script>

<style scoped>
.error {
  color: red;
  margin-top: 20px;
}
</style>
