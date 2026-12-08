      // Diagnosis only. Hold the attached terminal's real start until the test observes its row.
      const diagnosis = localStorage.getItem('vrt.blankTitleReopen');
      if (diagnosis && this.shellLaunchConfig.attachPersistentProcess?.titleSource === 1 &&
          this.shellLaunchConfig.executable?.split('/').at(-1) === 'bash') {
        localStorage.removeItem('vrt.blankTitleReopen');
        const attachment = this.shellLaunchConfig.attachPersistentProcess;
        await new Promise((resolve) => {
          const timer = setTimeout(() => {
            globalThis.__vrtBlankTitleGate.phase = 'timed-out';
            resolve();
          }, 60000);
          globalThis.__vrtBlankTitleGate = {
            token: diagnosis, phase: 'held', instanceId: this._instanceId,
            persistentId: attachment.id, savedTitle: attachment.title,
            executable: this.shellLaunchConfig.executable,
            release() {
              if (this.phase !== 'held') { return false; }
              clearTimeout(timer);
              this.phase = 'released';
              resolve();
              return true;
            }
          };
        });
      }
