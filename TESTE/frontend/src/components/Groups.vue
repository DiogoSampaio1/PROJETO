<template>
  <v-container>
    <v-text-field
        v-model="search"
        label="Pesquisar..."
        prepend-inner-icon="mdi-magnify"
        variant="outlined"
        hide-details
        single-line
      ></v-text-field>
    <v-btn color="primary" @click="openAddDialog">Adicionar Grupo</v-btn>
    <v-data-table
      :headers="headers"
      :items="filteredItems"
      class="elevation-1"
      item-value="group_id"
      item-key="group_id"
      :search="search"
    >
      <template v-slot:item.action="{ item }">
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
          <v-form ref="form" v-model="valid" lazy-validation @submit.prevent>
            <v-text-field v-model="editedItem.group_name" label="Nome Atual do Grupo" :rules="rules" required></v-text-field>
            <v-text-field v-model="editedItem.new_group_name" label="Novo Nome do Grupo"></v-text-field>
          </v-form>
        </v-card-text>
        <v-card-actions>
          <v-spacer></v-spacer>
          <v-btn color="blue darken-1" text @click="closeEditDialog">Cancelar</v-btn>
          <v-btn color="blue darken-1" text @click="saveEdit">Confirmar</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Add Dialog -->
    <v-dialog v-model="addDialog" max-width="500px">
      <v-card>
        <v-card-title>
          <span class="headline">Add Group</span>
        </v-card-title>
        <v-card-text>
          <v-form ref="addForm" v-model="addValid" lazy-validation @submit.prevent>
            <v-text-field v-model="newItem.group_name" label="Nome do Grupo" :rules="rules" required></v-text-field>
          </v-form>
        </v-card-text>
        <v-card-actions>
          <v-spacer></v-spacer>
          <v-btn color="blue darken-1" text @click="closeAddDialog">Cancelar</v-btn>
          <v-btn color="blue darken-1" text @click="saveAdd">Confirmar</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
</template>

<script lang="ts">
import { defineComponent, ref, onMounted, computed } from 'vue';
import axios from 'axios';

interface Groups {
  group_id?: number; // Make group_id optional for new entries
  group_name: string;
  new_group_name?: string;
}

export default defineComponent({
  setup() {
    const headers = ref([
      { text: 'ID do Grupo', value: 'group_id', title: 'ID do Grupo' },
      { text: 'Nome do Grupo', value: 'group_name', title: 'Nome do Grupo' },
      { text: 'Actions', value: 'action', sortable: false }
    ]);

    const items = ref<Groups[]>([]);
    const search = ref('');
    const dialog = ref(false);
    const addDialog = ref(false);
    const editedItem = ref<Groups | null>(null);
    const newItem = ref<Groups>({
      group_name: ''
    });
    const valid = ref(false);
    const addValid = ref(false);

    const rules = [
      (v: any) => !!v || 'Obrigatório',
    ];

    const formTitle = ref('');

    const fetchGroups = () => {
      axios.get<Groups[]>('http://127.0.0.1:5000/group')
        .then(response => {
          items.value = response.data;
        })
        .catch(err => {
          console.error('Axios error:', err);
          if (err.response) {
            const message = err.response.data.message;

            alert(message);
          }
          else {
            alert('Aconteceu um problema de rede ou outro tipo de falha.');
          }
        });
    };

    const closeEditDialog = () => {
      dialog.value = false;
    };

    const closeAddDialog = () => {
      addDialog.value = false;
    };

    const saveEdit = () => {
      if (valid.value && editedItem.value) {
        const payload = {
          group_name: editedItem.value.group_name,
          new_group_name: editedItem.value.new_group_name || editedItem.value.group_name
        };

        axios.put('http://127.0.0.1:5000/group', payload)
          .then(response => {
            closeEditDialog();
            fetchGroups(); // Refresh the table data
          })
          .catch(err => {
            console.error('Axios error:', err);
            if (err.response) {
              const message = err.response.data.message;

              alert(message);
            }
            else {
              alert('Aconteceu um problema de rede ou outro tipo de falha.');
            }
          });
      }
    };

    const saveAdd = () => {
      if (addValid.value && newItem.value) {
        axios.post('http://127.0.0.1:5000/group', newItem.value)
          .then(response => {
            closeAddDialog();
            fetchGroups(); // Refresh the table data
          })
          .catch(err => {
            console.error('Axios error:', err);
            if (err.response) {
              const message = err.response.data.message;

              alert(message);
            }
            else {
              alert('Aconteceu um problema de rede ou outro tipo de falha.');
            }
          });
      }
    };

    const openAddDialog = () => {
      newItem.value = {
        group_name: ''
      };
      addDialog.value = true;
    };

    const editItem = (item: Groups) => {
      editedItem.value = { ...item, new_group_name: item.group_name };
      formTitle.value = 'Editar Grupo';
      dialog.value = true;
    };

    const deleteItem = (item: Groups) => {
      axios.delete('http://127.0.0.1:5000/group', {
        params: {
          group_name: item.group_name
        }
      })
      .then(response => {
        fetchGroups(); // Refresh the table data
      })
      .catch(err => {
        console.error('Axios error:', err);
      });
    };

    const filteredItems = computed(() => {
      if (!search.value) {
        return items.value;
      }
      return items.value.filter(item => {
        return Object.values(item).some(value =>
          String(value).toLowerCase().includes(search.value.toLowerCase())
        );
      });
    });

    onMounted(() => {
      fetchGroups(); // Fetch Group when the component is mounted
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